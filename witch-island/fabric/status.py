# Original effect silhouettes in a shared 16-pixel palette
art={}
def sprite(*rows):
 return [s.center(16,'.') for s in (list(rows)+['']*(16-len(rows)))]
art['witch']=sprite('','x','xpx','xprpx','xprGrpx','xprWWGrpx','xprWWGrpx','xprGrpx','xprpx','xpx','xx...x...xx','xxrp..x..prxx','xxppxppxx','xrxrx','xpx')
art['slayer']=sprite('','............GG','...........GWG','..........GWG','.........GWG','..G.....GWG','..GG...GWG','...GG.GWG','....GGWG','....gGGG','...gG..GG','..gG....G','GGG','GG')
art['suppress']=sprite('','m','mvm','mBvm','mBBbvm','mBBbbvm','mBBbbbvm','mbbbbkvmm','mvbkkvmm','mvvvmm','mmmmm','xx..xx','xxpxx','xpx','x')

art['justice']=sprite('','G','GWG','G','GGGGGGGWGGGGGGG','G.....G.....G','G.G....G....G.G','G...G..G..G...G','GGGGG..G..GGGGG','gGGGg..G..gGGGg','G','GWG','GGGGG','ggggggg')
art['sight']=sprite('','B','B.....B.....B','b...b...b','BBBBB','BBBWWbWWBBB','BBWWBbBWWBB','BBWWWbkbWWWBB','BWWWWbkbWWWWB','BBWWBbBWWBB','BBBWWbWWBBB','BBBBB','B...B...B','B')
