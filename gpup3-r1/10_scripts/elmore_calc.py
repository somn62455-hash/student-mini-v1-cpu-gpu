R=[1.7833,238.129,46.7363,49.3861,46.8785,48.819,4.5,10.5271]
# node order: clk_i -> 4:16 -> 4:18 -> 4:94 -> 4:177 -> 4:255 -> 4:327 -> 4:331 -> 29392:A
local=[0.000489922,0.0625976+0.000000138+0.000009523+0.000050356,0.0761881+0.0325219+0.000577886+0.0,
       0.0284059+0.00129117+0.00404512,0.0284462+0.00102349+0.00378003,0.0279098+0.00562581,
       0.013789+0.0000855+0.0000812+0.0003218+0.0046308,0.0000617139,0.0000617139]
# local after node0: cap at node i (i=0 source, 1..8 path nodes); R[i] connects node i -> i+1
# downstream cap for R[i] = sum local[i+1:]
e=0.0
for i,r in enumerate(R):
    c=sum(local[i+1:])
    # for i=0 (source pin to first branch), include local[1] too as downstream
    e+=r*c
    print(i+1,'R_ohm',r,'C_down_pF',round(c,6),'R*C_ps',round(r*c,3))
print('Elmore_ps',round(e,2),'Elmore_ns',round(e/1000,4))
print('total_net_cap_pF',round(sum(local),6))
