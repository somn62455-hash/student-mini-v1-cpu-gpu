#include "Vgate_tb.h"
#include "verilated.h"
#include "/home/nay/cpup3/work_gate/state_access.h"
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>

static int WI, WO;
static int NWI, NWO;

static void parse_hex(const std::string &hex, int width, int nwords, uint64_t *out) {
  for (int i = 0; i < nwords; ++i) out[i] = 0;
  int pos = (int)hex.size();
  for (int w = 0; w < nwords && pos > 0; ++w) {
    int start = pos > 16 ? pos - 16 : 0;
    uint64_t v = 0;
    for (int i = start; i < pos; ++i) {
      char c = hex[i]; int d;
      if (c >= '0' && c <= '9') d = c - '0';
      else if (c >= 'a' && c <= 'f') d = c - 'a' + 10;
      else if (c >= 'A' && c <= 'F') d = c - 'A' + 10;
      else d = 0;
      v = (v << 4) | (uint64_t)d;
    }
    out[w] = v;
    pos = start;
  }
}

int main(int argc, char **argv) {
  if (argc < 3) { std::fprintf(stderr, "usage: %s trace out.json [--max-cycles N] [--check-from K]\n", argv[0]); return 2; }
  std::string trace_path = argv[1], out_path = argv[2];
  long long max_cycles = -1, check_from = 1;
  std::map<long long,std::string> dump_at;
  for (int i = 3; i < argc; ++i) {
    if (!std::strcmp(argv[i], "--max-cycles") && i + 1 < argc) max_cycles = std::atoll(argv[++i]);
    else if (!std::strcmp(argv[i], "--check-from") && i + 1 < argc) check_from = std::atoll(argv[++i]);
    else if (!std::strcmp(argv[i], "--dump-state-at") && i + 1 < argc) {
      std::string spec = argv[++i]; size_t c = spec.find(':');
      if (c != std::string::npos) dump_at[std::atoll(spec.c_str())] = spec.substr(c + 1);
    }
  }
  std::ifstream in(trace_path);
  std::string line;
  WI = 0; WO = 0;
  std::streampos data_pos = 0;
  while (std::getline(in, line)) {
    if (line.size() >= 2 && line[0] == 'L' && line[1] == ' ') {
      std::istringstream ss(line); std::string L, kind, name; int w;
      ss >> L >> kind >> name >> w;
      if (kind == "I") WI += w;
      else if (kind == "O") WO += w;
    } else { break; }
  }
  NWI = std::max(1, (WI + 63) / 64); NWO = std::max(1, (WO + 63) / 64);
  auto context = std::make_unique<VerilatedContext>();
  context->commandArgs(argc, argv);
  auto top = std::make_unique<Vgate_tb>(context.get());
  top->sys_clk = 0; top->eval();
  uint64_t in_words[3] = {0,0,0}, exp_words[3] = {0,0,0}, act_words[3] = {0,0,0};
  bool have_out = false;
  long long cursor = 0, cycles = 0, checked = 0, mismatched = 0, first_bad = -1;
  long long events = 0;
  auto set_inputs = [&]() {
    top->in_w0 = (uint32_t)(in_words[0] & 0xffffffffULL);
    top->in_w1 = (uint32_t)(in_words[0] >> 32);
    top->in_w2 = (uint32_t)(in_words[1] & 0xffffffffULL);
    top->in_w3 = (uint32_t)(in_words[1] >> 32);
    top->in_w4 = (uint32_t)(in_words[2] & 0xffffffffULL);
    top->in_w5 = (uint32_t)(in_words[2] >> 32);
  };
  auto get_outputs = [&]() {
    act_words[0] = (uint64_t)top->out_w0 | ((uint64_t)top->out_w1 << 32);
    act_words[1] = (uint64_t)top->out_w2 | ((uint64_t)top->out_w3 << 32);
    act_words[2] = (uint64_t)top->out_w4 | ((uint64_t)top->out_w5 << 32);
  };
  auto run_cycle = [&](long long k) {
    auto it = dump_at.find(k);
    if (it != dump_at.end()) write_state(top.get(), it->second.c_str());
    top->sys_clk = 0;
    set_inputs();
    top->eval();
    if (have_out && k >= check_from) {
      get_outputs();
      ++checked;
      bool bad = false;
      for (int w = 0; w < NWO; ++w) if (act_words[w] != exp_words[w]) { bad = true; break; }
      if (bad) { if (first_bad < 0) first_bad = k; ++mismatched; }
    }
    top->sys_clk = 1;
    top->eval();
    ++cycles;
  };
  // rewind to after header
  in.clear(); in.seekg(data_pos);
  while (std::getline(in, line)) {
    if (line.empty()) continue;
    if (line[0] == 'L') continue;
    ++events;
    char tag = line[0];
    size_t sp = line.find(' ');
    if (sp == std::string::npos) continue;
    long long k = std::atoll(line.c_str() + sp + 1);
    if (tag == 'E') {
      while (cursor < k && !(max_cycles >= 0 && cursor >= max_cycles)) run_cycle(cursor++);
      break;
    }
    if (max_cycles >= 0 && k > max_cycles && cursor >= max_cycles) break;
    while (cursor < k && !(max_cycles >= 0 && cursor >= max_cycles)) run_cycle(cursor++);
    if (max_cycles >= 0 && k >= max_cycles) break;
    if (tag == 'I') {
      size_t p2 = line.find(' ', sp + 1);
      std::string hex = p2 == std::string::npos ? "" : line.substr(p2 + 1);
      parse_hex(hex, WI, NWI, in_words);
    } else if (tag == 'O') {
      size_t p2 = line.find(' ', sp + 1);
      std::string hex = p2 == std::string::npos ? "" : line.substr(p2 + 1);
      parse_hex(hex, WO, NWO, exp_words);
      have_out = true;
    }
  }
  std::ofstream rep(out_path);
  rep << "{\"cycles\": " << cycles << ", \"checked_cycles\": " << checked
      << ", \"mismatched_cycles\": " << mismatched << ", \"first_mismatch_cycle\": " << first_bad
      << ", \"events\": " << events << ", \"WI\": " << WI << ", \"WO\": " << WO << "}\n";
  std::printf("cycles=%lld checked=%lld mismatched=%lld first_bad=%lld\n", cycles, checked, mismatched, first_bad);
  top->final();
  return mismatched ? 1 : 0;
}
