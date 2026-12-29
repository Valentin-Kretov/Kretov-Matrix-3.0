groups=[
['blackout power','electricity outage','grid failure','backup generator','emergency supply'],
['freezer cold','refrigeration','chilled storage','cooling temperature','icebox'],
['rain precipitation','rainfall','storm water','wet weather','downpour'],
['ship cargo','freight vessel','boat load','maritime capacity','nautical payload'],
['aircraft flight','plane airborne','jet altitude','aviation height','airliner'],
['velocity speed','rapid motion','pace travel','distance rate','fast movement'],
['cost price','budget spending','fee charge','payment expense','purchase amount'],
['battery capacity','rechargeable cell','accumulator energy','charge endurance','portable runtime'],
['depth ocean','underwater dive','sea level','submerged','diver descent'],
['bridge length','river crossing','viaduct span','overpass','suspension deck'],
['hospital patients','clinical beds','medical admissions','infirmary','healthcare occupancy'],
['train schedule','rail departure','locomotive arrival','railway station','transit timetable'],
['security cipher','encryption password','access credential','login secret','vault passcode'],
['bread baking','oven heat','pastry cooking','bakery','loaf preparation'],
['mountain summit','peak elevation','hill height','ridge','cliff ascent'],
['garden orchard','fruit trees','farm crop','agricultural yield','harvest'],
]
def rawhash(w):
    h=2166136261
    for b in w.lower().encode(): h=((h^b)*16777619)&0xffffffff
    return h
