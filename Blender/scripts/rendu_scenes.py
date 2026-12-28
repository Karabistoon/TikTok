# Rend les six scenes a la suite, en arriere-plan.
import bpy,subprocess,os,sys
D=os.path.dirname(os.path.abspath(sys.argv[sys.argv.index('--python')+1]))
for n in('1_voyage','2_quai','3_pont','4_mer','5_epave','6_enquete'):
    if os.path.exists(os.path.join(D,n+'.ok')):continue
    with open(os.path.join(D,n+'.log'),'w') as l:c=subprocess.run([bpy.app.binary_path,'-b',os.path.join(D,n+'.blend'),'-a'],stdout=l,stderr=l).returncode
    open(os.path.join(D,n+('.ok' if c==0 else '.erreur')),'w').close()
open(os.path.join(D,'TERMINE.txt'),'w').close()
