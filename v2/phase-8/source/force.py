"""Force sensitivities only. No qualification, no motion."""
from module import *
def run():
    rho=.0078
    v=cartridge()
    items=[[k,round(s.Volume(),5),rho,round(s.Volume()*rho,6)] for k,(s,g,c) in v.items() if g in ('pinH','linkH','axleH')]
    items.append(['Plunger from NSF','','',3.0])
    archive('moving_mass',['Part','Volume mm3','Assumed g per mm3','Mass g'],items)
    weight=sum(a[3] for a in items)*.00980665
    print(items,weight)
    tab=[]
    for H in [17.,15.2]:
        for L0 in [17.6,18.8,20.]:
            for drop in [0,.4,.8,1.2,1.6,2.,2.4,2.65,3.,3.2]:
                for drag in [0.,.03,.08,.12]:
                    gap=3.2-drop;length=H-drop
                    spring=.072*(L0-length)
                    ret=spring-weight-drag
                    pull=spring+drag
                    tab.append([H,L0,drop,round(gap,3),round(length,3),round(spring,5),round(weight,6),drag,round(ret,6),round(pull,5),round(pull*1.5,5)])
    archive('loads',['Home L mm','Trial free L mm','Drop mm','Assumed remaining pull mm','Spring L mm','Return spring N','Weight N','Assumed drag N','Net return N','Pull N with zero gravity credit','Proposed screen x1.5 N'],tab)
    rows=[]
    for thick in [.94,1.]:
        for tf in [2.15,2.23]:
            for play in [.1,.2]:
                for err in [0,.05,.10,.15,.20]:
                    lift=42.5-39.2-thick-tf
                    for height in (2.80,2.65):
                        remaining=3.2-height-lift-play-err
                        rows.append([height,thick,tf,round(lift,5),play,err,round(remaining,5),'yes' if remaining>=.2-1e-9 else 'no'])
    archive('tip_clearance',['High tip mm','Ring mm','Flange mm','Potential float mm','Reversal loss mm','Other error mm','Clearance mm','Meets illustrative 0.20 mm'],rows)
    print(tab[0],tab[120],tab[-3])
    assert tab[0][-3]<0 and tab[121][-3]>.08 and tab[-3][-1]==.909
if __name__=='__main__':run()
