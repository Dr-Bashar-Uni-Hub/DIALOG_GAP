import sys; sys.path.insert(0, sys.argv[1]); import dg2
from fractions import Fraction as F
Q="Which?\nA: red\nB: the Moon\nC: blue\nD: green\nReturn your answer on a separate line as FINAL: option label."
Q1="Which?\n1: red\n2: blue\n3: x\n4: y\nReturn"
cases=[
 ("FINAL: B","choice",Q,"B"),("**FINAL:** (B)","choice",Q,"B"),("FINAL: B. the Moon","choice",Q,"B"),
 ("Final Answer: the Moon","choice",Q,"B"),("FINAL: A\nFINAL: B","choice",Q,None),("The answer is C.","choice",Q,"C"),
 ("FINAL: Option D","choice",Q,"D"),("FINAL: 2","choice",Q1,"2"),("FINAL: E","choice",Q,None),
 ("FINAL: $1,200.50","number","",F("1200.50")),("FINAL: -3 dollars","number","",F(-3)),("FINAL: 3/4","number","",F(3,4)),
 ("\\boxed{\\frac{3}{4}}","number","",F(3,4)),("FINAL: 50%","number","",F(50)),("no answer here","number","",None),
 ("FINAL: 14\nFINAL: 14","number","",F(14)),("Therefore, FINAL: 14","number","",F(14)),("FINAL: 1,000,000","number","",F(1000000)),
 ("So she earns **$132** in total.","number","",F(132)),
]
bad=0
for resp,kind,q,exp in cases:
    got=dg2.extract(resp,kind,q)[0]
    if got!=exp: bad+=1; print("FAIL",repr(resp),got,exp)
c=dg2.score_record({"response":"FINAL: 5\nCONFIDENCE: 85%","history":"C0"},{"kind":"number","gold":"5","question":""})
assert c["confidence"]==85 and c["label"]==1, c
assert dg2.holm([0.01,0.04,0.03])==[0.03,0.06,0.06]
print("unit cases:",len(cases),"failures:",bad)
