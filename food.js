// Everything edible: what it costs, how it tastes, when it is at its best, and what is hidden about it.
// tastes run [salt, acid, richness, sweetness, crunch]
const TASTES=['salt','acid','rich','sweet','crunch'],TASTE_NAME=['Salt','Acid','Richness','Sweetness','Crunch'],TOO=['too salty','too sharp','too rich','too sweet','all crunch'],LACK=['underseasoned','flat, with no acid','thin','missing any sweetness','soft all the way through'];
// where a finished plate should land, from and to
const ZONE=[[2,4],[2,4],[2,4],[1,3],[2,4]];
const SEASONS=['Spring','Summer','Autumn','Winter'],SEASON_DAYS=8;
const X=(id,slot,name,short,cost,t,o={})=>({id,slot,name,short,cost,t,veg:1,...o});
const FOOD=[
  X('scallops','main','Scallops','Scallops',11,[1,0,1,2,0],{veg:0,from:'sea',peak:3,off:1,work:1}),
  X('beef','main','Beef fillet','Beef',12,[1,0,3,0,0],{veg:0,from:'land',work:1}),
  X('duck','main','Duck leg','Duck leg',10,[1,0,3,1,0],{veg:0,from:'land',peak:2,off:1,work:1}),
  X('salmon','main','Salmon','Salmon',9,[2,0,2,0,0],{veg:0,from:'sea',peak:1,off:3}),
  X('shrimp','main','Shrimp','Shrimp',9,[1,0,1,2,0],{veg:0,from:'sea',peak:1,off:3}),
  X('pasta','main','Angel hair pasta','Pasta',4,[1,0,1,1,0],{from:'grain'}),
  X('risotto','main','Risotto','Risotto',5,[0,0,2,1,0],{from:'grain',work:1}),
  X('soup','main','Velvet soup','Soup',3,[1,0,1,0,0],{from:'garden'}),
  X('chicken','main','Roast chicken','Chicken',6,[1,0,2,0,1],{veg:0,from:'land',work:1}),
  X('lamb','main','Lamb rack','Lamb',14,[1,0,3,0,1],{veg:0,from:'land',peak:0,off:2,work:1}),
  X('octopus','main','Grilled octopus','Octopus',11,[2,0,1,0,0],{veg:0,from:'sea',peak:1,off:3,work:1}),
  X('cod','main','Miso black cod','Black cod',13,[1,0,2,1,0],{veg:0,from:'sea',peak:3,off:1}),
  X('tuna','main','Tuna crudo','Tuna',12,[0,0,1,0,0],{veg:0,from:'sea',peak:1,off:3,raw:1}),
  X('burrata','main','Burrata and tomatoes','Burrata',7,[0,1,3,0,0],{from:'dairy',peak:1,off:3,raw:1}),
  X('cauli','main','Cauliflower steak','Cauliflower',4,[0,0,1,1,1],{from:'garden',peak:2,off:1}),
  X('ravioli','main','Ricotta ravioli','Ravioli',5,[1,0,2,1,0],{from:'grain',work:1}),
  X('lobster','main','Lobster','Lobster',22,[1,0,2,3,0],{veg:0,from:'sea',rare:1,work:1}),
  X('wagyu','main','Wagyu','Wagyu',27,[1,0,4,1,0],{veg:0,from:'land',rare:1,work:1}),
  X('butter','sauce','Lemon butter','lemon butter',2,[1,2,2,0,0]),X('pea','sauce','Pea puree','pea',2,[0,1,0,2,0],{peak:0,off:2}),X('carrot','sauce','Carrot and ginger','carrot',1.5,[0,1,0,3,0],{peak:2,off:1}),X('jus','sauce','Red wine jus','red wine',3,[3,1,1,0,0],{veg:0}),X('orange','sauce','Orange sauce','orange',2.5,[0,2,0,3,0],{peak:3,off:1}),X('saffron','sauce','Saffron cream','saffron',3.5,[1,0,2,0,0]),X('tomato','sauce','Tomato sauce','tomato',1.5,[1,3,0,1,0],{peak:1,off:3}),X('pesto','sauce','Basil pesto','pesto',2,[2,1,2,0,0],{peak:1,off:3}),X('parm','sauce','Parmesan cream','parmesan',2,[3,0,1,0,0]),X('pumpkin','sauce','Roast pumpkin','pumpkin',1.5,[0,0,1,3,0],{peak:2,off:0}),X('beet','sauce','Beetroot','beetroot',1.5,[0,1,0,3,0],{peak:2,off:1}),
  X('peppercorn','sauce','Peppercorn cream','peppercorn',2.5,[2,0,2,0,0]),X('chimi','sauce','Chimichurri','chimichurri',2,[1,3,1,0,0],{peak:1}),X('romesco','sauce','Romesco','romesco',2.5,[1,2,0,1,1],{peak:2}),X('brownbutter','sauce','Brown butter','brown butter',2,[1,0,3,1,0]),X('cherry','sauce','Cherry and port','cherry',3,[0,2,0,3,0],{peak:1,off:0}),X('miso','sauce','Miso glaze','miso',2.5,[2,0,1,2,0],{}),X('dashi','sauce','Warm dashi','dashi',2,[2,1,0,0,0],{veg:0}),
  X('t_caviar','top','Caviar and cream','caviar',9,[3,0,1,0,1],{veg:0,glam:1}),X('t_cress','top','Micro cress','cress',1,[0,1,0,0,1],{peak:0,off:3}),X('t_basil','top','Basil','basil',1.5,[0,1,0,1,0],{peak:1,off:3}),X('t_dill','top','Dill','dill',1,[0,2,0,0,0],{peak:0,off:3}),X('t_thyme','top','Thyme','thyme',1,[1,0,0,0,0]),X('t_parm','top','Shaved parmesan','shaved parmesan',2.5,[2,0,1,0,1]),X('t_crouton','top','Croutons','croutons',1,[0,0,0,0,3]),X('t_smoke','top','Smoked salt','smoked salt',1.5,[2,0,0,0,1]),X('t_truffle','top','Black truffle','truffle',14,[1,0,2,0,0],{rare:1,glam:1}),X('t_gold','top','Gold leaf','gold leaf',8,[0,0,0,0,0],{gift:1,glam:1}),
  X('t_sage','top','Crispy sage','crispy sage',1,[1,0,0,0,2],{peak:2}),X('t_shallots','top','Crispy shallots','crispy shallots',1.5,[1,0,0,1,3]),X('t_pancetta','top','Pancetta','pancetta',2.5,[3,0,1,0,2],{veg:0}),X('t_roe','top','Salmon roe','salmon roe',5,[2,1,1,0,1],{veg:0,peak:2,off:1}),X('t_chives','top','Chives','chives',.8,[0,1,0,0,1],{peak:0,off:3}),X('t_horseradish','top','Fresh horseradish','horseradish',1,[0,2,-1,0,1],{peak:3}),X('t_crumbs','top','Toasted breadcrumbs','breadcrumbs',.6,[1,0,0,0,3]),
  X('a_currant','accent','Red currants','currants',2,[0,2,0,1,0],{peak:1,off:3}),X('a_chili','accent','Chili','chili',1,[0,1,-1,0,1]),X('a_seeds','accent','Toasted seeds','toasted seeds',1.5,[0,0,1,0,2],{peak:2}),X('a_oil','accent','Herb oil','herb oil',1.5,[0,0,1,0,0]),X('a_garlic','accent','Confit garlic','garlic',1.5,[1,0,1,1,0]),X('a_pearls','accent','Yuzu pearls','yuzu pearls',5,[0,3,0,0,1],{gift:1}),
  X('a_capers','accent','Capers','capers',1,[2,2,0,0,0]),X('a_hazel','accent','Roasted hazelnuts','hazelnuts',2,[0,0,1,1,2],{peak:2}),X('a_pom','accent','Pomegranate','pomegranate',2,[0,2,0,2,1],{peak:2,off:1}),X('a_bgarlic','accent','Black garlic','black garlic',4,[1,1,1,2,0],{}),
  X('s_asparagus','side','Asparagus','asparagus',2,[0,1,0,0,2],{peak:0,off:2}),X('s_carrots','side','Roast carrots','roast carrots',1,[0,0,0,2,1],{peak:2,off:1}),X('s_mush','side','Mushrooms','mushrooms',3,[1,0,1,0,0],{peak:2,off:1}),X('s_tomato','side','Cherry tomatoes','tomatoes',1.5,[0,3,0,1,0],{peak:1,off:3}),X('s_citrus','side','Grapefruit','grapefruit',2,[0,3,0,1,0],{peak:3,off:1}),X('s_kumquat','side','Kumquat','kumquat',2,[0,2,0,2,0],{peak:3,off:1}),X('s_cucumber','side','Cucumber','cucumber',1,[0,1,0,0,2],{peak:1,off:3}),
  X('s_lemon','side','Charred lemon','charred lemon',1,[0,3,0,0,0],{}),X('s_potato','side','Crispy potatoes','crispy potatoes',1.5,[1,0,1,0,3],{}),X('s_fig','side','Figs','figs',3,[0,1,0,3,0],{peak:2,off:3}),X('s_radish','side','Pickled radish','pickled radish',1,[1,3,0,0,1],{})
];
// one more taste table: how each cooking style changes a main, and (kept from the player) how well it suits it
const K=(name,t,fit,why)=>({name,t,fit,why});
const COOKS={
  scallops:{gentle:K('Barely seared',[0,0,0,1,0],1),classic:K('Golden',[0,0,0,0,1],8),hard:K('Hard seared',[1,0,0,-1,2],-20,'The hard sear turned the scallops to rubber.')},
  beef:{gentle:K('Rare',[0,0,0,0,0],3),classic:K('Medium rare',[0,0,0,0,1],8),hard:K('Well done',[1,0,-1,0,1],-22,'Well done took all the juice out of the beef.')},
  duck:{gentle:K('Slow-cooked',[0,0,0,1,0],8),classic:K('Roasted',[0,0,0,0,1],2),hard:K('Extra crisp',[1,0,-1,0,2],-18,'Pushing the duck that far dried it out.')},
  salmon:{gentle:K('Cured',[0,0,0,1,0],7),classic:K('Smoked',[1,0,0,0,0],5),hard:K('Torched',[0,0,0,0,1],-18,'The torch cooked the cure right out of the salmon.')},
  shrimp:{gentle:K('Poached',[0,0,0,0,0],-15,'Poached shrimp tasted of very little.'),classic:K('Seared',[0,0,1,0,1],8),hard:K('Charred',[1,0,0,-1,2],3)},
  pasta:{gentle:K('Al dente',[0,0,0,0,1],5),classic:K('Tossed in sauce',[1,0,1,0,0],8),hard:K('Pan-crisped',[1,0,0,0,3],-16,'Crisping the pasta left it brittle.')},
  risotto:{gentle:K('Loose',[0,0,-1,0,0],-15,'The risotto was too loose to hold its flavor.'),classic:K('Creamy',[0,0,1,0,0],8),hard:K('Toasted',[1,0,0,0,2],3)},
  soup:{gentle:K('Light',[0,0,-1,0,0],-14,'The soup was thin.'),classic:K('Velvet',[0,0,1,0,0],7),hard:K('Fire-roasted',[1,0,0,1,0],5)},
  chicken:{gentle:K('Slow-roasted',[0,0,0,0,0],4),classic:K('Crisp skin',[1,0,0,0,1],8),hard:K('Blackened',[1,0,-1,0,1],-15,'Blackening the skin dried out the chicken.')},
  lamb:{gentle:K('Pink all through',[0,0,0,0,0],8),classic:K('Herb-crusted',[0,0,0,0,1],5),hard:K('Charred',[1,0,-1,0,1],-20,'Charring the lamb burned the herbs and cost you the pink.')},
  octopus:{gentle:K('Braised soft',[0,0,0,1,0],-12,'Braised and left at that, the octopus was only soft.'),classic:K('Grilled',[0,0,0,0,1],8),hard:K('Charred tips',[1,0,0,-1,2],4)},
  cod:{gentle:K('Steamed',[0,0,0,0,0],-16,'Steaming the cod washed the glaze away.'),classic:K('Glazed',[0,0,0,1,0],8),hard:K('Blistered',[1,0,0,0,1],5)},
  tuna:{gentle:K('Raw',[0,0,0,0,0],8),classic:K('Seared edges',[0,0,0,0,1],5),hard:K('Cooked through',[1,0,-1,0,1],-28,'Cooked-through tuna. You could hear the food lovers sigh.')},
  burrata:{gentle:K('Torn open',[0,0,0,0,0],8),classic:K('Smoked',[1,0,0,0,0],5),hard:K('Torched',[1,0,0,1,1],-12,'The torch turned the cream inside to rubber.')},
  cauli:{gentle:K('Steamed in butter',[0,0,1,0,-1],-14,'Steamed cauliflower tasted like a hospital.'),classic:K('Roasted',[0,0,0,1,0],8),hard:K('Flame-grilled',[1,0,0,0,1],6)},
  ravioli:{gentle:K('Just boiled',[0,0,0,0,0],6),classic:K('Finished in the pan',[0,0,1,0,1],8),hard:K('Fried crisp',[1,0,0,0,3],-15,'Fried hard, the ravioli lost everything soft inside.')},
  lobster:{gentle:K('Butter-poached',[0,0,1,0,0],8),classic:K('Roasted',[0,0,0,0,1],1),hard:K('Charred',[1,0,0,-1,1],-22,'Charring lobster is a sad way to spend that much money.')},
  wagyu:{gentle:K('Rare',[0,0,0,0,0],-13,'Rare wagyu never got warm enough to melt.'),classic:K('Medium rare',[0,0,0,0,1],8),hard:K('Well done',[1,0,-2,0,1],-28,'Well-done wagyu. The kitchen went quiet.')}
};
const LOOK={scallops:'hard',beef:'classic',duck:'classic',salmon:'gentle',shrimp:'gentle',pasta:'gentle',risotto:'classic',soup:'classic',lobster:'gentle',wagyu:'',chicken:'classic',lamb:'classic',octopus:'classic',cod:'classic',tuna:'gentle',burrata:'gentle',cauli:'classic',ravioli:'gentle'}; // the style already in the base picture
const FOR={ // what can go with what
  scallops:{sauce:['butter','pea','carrot','jus','brownbutter'],side:['s_asparagus','s_carrots','s_mush','s_tomato','s_citrus','s_kumquat','s_cucumber','s_lemon']},beef:{sauce:['jus','butter','carrot','pea','peppercorn','chimi'],side:['s_asparagus','s_carrots','s_mush','s_tomato','s_citrus','s_kumquat','s_cucumber','s_potato','s_radish']},duck:{sauce:['orange','jus','carrot','cherry'],side:['s_asparagus','s_carrots','s_mush','s_tomato','s_citrus','s_kumquat','s_cucumber','s_fig']},salmon:{sauce:['pea','butter','carrot','miso'],side:['s_asparagus','s_carrots','s_mush','s_citrus','s_kumquat','s_cucumber','s_lemon','s_radish']},shrimp:{sauce:['saffron','butter','pea','romesco','chimi'],side:['s_asparagus','s_carrots','s_mush','s_tomato','s_citrus','s_kumquat','s_cucumber','s_lemon']},
  chicken:{sauce:['peppercorn','brownbutter','romesco'],side:['s_potato','s_lemon','s_carrots','s_mush','s_asparagus','s_fig']},lamb:{sauce:['jus','cherry','chimi'],side:['s_potato','s_fig','s_carrots','s_asparagus','s_mush']},octopus:{sauce:['romesco','butter','chimi'],side:['s_potato','s_lemon','s_citrus','s_tomato']},cod:{sauce:['miso','dashi'],side:['s_radish','s_lemon','s_cucumber','s_mush','s_asparagus']},tuna:{sauce:['dashi','butter','orange'],side:['s_radish','s_cucumber','s_citrus','s_lemon','s_asparagus']},
  burrata:{sauce:['pesto','tomato'],side:['s_fig','s_citrus','s_asparagus','s_radish']},cauli:{sauce:['romesco','brownbutter','saffron'],side:['s_lemon','s_mush','s_carrots','s_tomato']},ravioli:{sauce:['brownbutter','tomato','parm'],side:['s_mush','s_tomato','s_asparagus']},
  pasta:{sauce:['tomato','pesto'],side:['s_asparagus','s_carrots','s_mush','s_tomato']},risotto:{sauce:['parm','saffron'],side:['s_asparagus','s_carrots','s_mush','s_tomato']},soup:{sauce:['pumpkin','pea','beet'],side:[]},lobster:{sauce:['butter','saffron','pea'],side:['s_asparagus','s_carrots','s_mush','s_tomato','s_citrus','s_kumquat','s_cucumber','s_lemon']},wagyu:{sauce:['jus','butter','carrot','pea','peppercorn'],side:['s_asparagus','s_carrots','s_mush','s_tomato','s_citrus','s_kumquat','s_cucumber','s_potato','s_radish']}
};
// what a cook would actually reach for with each main, best known first. anything else is still possible, under "Something unusual"
const FITS={
  scallops:{top:['t_pancetta','t_roe','t_chives','t_caviar','t_cress','t_dill','t_truffle','t_gold'],accent:['a_hazel','a_garlic','a_oil','a_seeds','a_pearls'],side:['s_lemon','s_asparagus','s_citrus','s_carrots','s_mush']},
  beef:{top:['t_shallots','t_horseradish','t_thyme','t_smoke','t_cress','t_parm','t_truffle','t_gold'],accent:['a_bgarlic','a_garlic','a_chili','a_oil'],side:['s_potato','s_mush','s_carrots','s_asparagus','s_tomato']},
  duck:{top:['t_thyme','t_cress','t_smoke','t_truffle','t_gold'],accent:['a_hazel','a_pom','a_currant','a_seeds','a_garlic'],side:['s_fig','s_kumquat','s_carrots','s_citrus','s_mush']},
  salmon:{top:['t_roe','t_chives','t_horseradish','t_dill','t_caviar','t_cress','t_smoke'],accent:['a_capers','a_pearls','a_oil','a_seeds'],side:['s_lemon','s_radish','s_cucumber','s_asparagus','s_citrus']},
  shrimp:{top:['t_roe','t_basil','t_dill','t_cress','t_caviar'],accent:['a_chili','a_garlic','a_oil','a_pearls'],side:['s_lemon','s_tomato','s_citrus','s_cucumber','s_asparagus']},
  pasta:{top:['t_crumbs','t_pancetta','t_sage','t_basil','t_parm','t_thyme','t_truffle'],accent:['a_chili','a_garlic','a_oil','a_seeds'],side:['s_tomato','s_mush','s_asparagus']},
  risotto:{top:['t_sage','t_pancetta','t_parm','t_thyme','t_truffle','t_cress','t_gold'],accent:['a_oil','a_garlic','a_seeds'],side:['s_mush','s_asparagus','s_carrots']},
  soup:{top:['t_sage','t_pancetta','t_chives','t_horseradish','t_crouton','t_thyme','t_basil','t_parm','t_truffle'],accent:['a_hazel','a_oil','a_seeds','a_chili'],side:[]},
  lobster:{top:['t_chives','t_caviar','t_cress','t_dill','t_basil','t_truffle','t_gold'],accent:['a_pearls','a_garlic','a_oil'],side:['s_lemon','s_asparagus','s_citrus','s_tomato','s_cucumber']},
  wagyu:{top:['t_shallots','t_horseradish','t_smoke','t_truffle','t_cress','t_thyme','t_gold'],accent:['a_bgarlic','a_garlic','a_seeds','a_oil'],side:['s_radish','s_potato','s_mush','s_asparagus','s_carrots']},
  chicken:{top:['t_sage','t_shallots','t_pancetta','t_thyme','t_truffle','t_gold'],accent:['a_garlic','a_capers','a_chili'],side:['s_potato','s_lemon','s_carrots','s_mush','s_asparagus']},
  lamb:{top:['t_shallots','t_thyme','t_cress','t_crumbs','t_gold'],accent:['a_pom','a_bgarlic','a_garlic'],side:['s_potato','s_fig','s_carrots','s_asparagus']},
  octopus:{top:['t_crumbs','t_smoke','t_cress','t_dill'],accent:['a_capers','a_chili','a_garlic'],side:['s_potato','s_lemon','s_tomato','s_citrus']},
  cod:{top:['t_roe','t_chives','t_cress','t_caviar'],accent:['a_bgarlic','a_seeds','a_chili','a_pearls'],side:['s_radish','s_cucumber','s_asparagus','s_lemon']},
  tuna:{top:['t_roe','t_chives','t_smoke','t_caviar','t_cress'],accent:['a_capers','a_pearls','a_chili','a_seeds','a_oil'],side:['s_radish','s_cucumber','s_citrus','s_lemon']},
  burrata:{top:['t_basil','t_cress','t_truffle','t_crumbs','t_gold'],accent:['a_oil','a_hazel','a_seeds'],side:['s_fig','s_citrus','s_asparagus']},
  cauli:{top:['t_shallots','t_crumbs','t_thyme','t_parm','t_truffle'],accent:['a_hazel','a_capers','a_pom','a_garlic','a_chili'],side:['s_lemon','s_mush','s_carrots','s_tomato']},
  ravioli:{top:['t_sage','t_parm','t_crumbs','t_basil','t_truffle','t_pancetta'],accent:['a_hazel','a_garlic','a_chili','a_oil'],side:['s_mush','s_asparagus','s_tomato']}
};
const TOPS=FOOD.filter(x=>x.slot==='top').map(x=>x.id),ACCENTS=FOOD.filter(x=>x.slot==='accent').map(x=>x.id);
// friends and enemies on the plate. found out by testing or serving, never told up front
const LOVES={scallops:['butter','carrot','t_caviar','t_cress','s_citrus','s_asparagus','a_seeds','a_garlic','brownbutter','t_pancetta','a_hazel','t_roe'],beef:['jus','t_thyme','t_smoke','s_mush','s_carrots','a_garlic','a_chili','peppercorn','chimi','t_shallots','t_horseradish','a_bgarlic','s_potato'],duck:['orange','jus','t_thyme','s_kumquat','s_carrots','a_currant','a_seeds','cherry','s_fig','a_pom','a_hazel'],salmon:['butter','pea','t_dill','t_caviar','s_cucumber','s_asparagus','a_pearls','miso','t_roe','t_chives','s_lemon','s_radish','a_capers'],shrimp:['saffron','butter','t_basil','a_chili','a_garlic','s_citrus','s_tomato','romesco','s_lemon'],pasta:['tomato','pesto','t_basil','t_parm','s_tomato','a_chili','a_garlic','t_crumbs','t_pancetta'],risotto:['parm','saffron','t_thyme','t_truffle','t_parm','s_mush','s_asparagus','t_sage','t_pancetta'],soup:['pumpkin','beet','t_crouton','t_thyme','a_seeds','a_oil','t_sage','t_pancetta','a_hazel'],lobster:['butter','saffron','t_caviar','t_gold','s_asparagus','a_pearls','t_cress','t_chives','s_lemon'],wagyu:['jus','t_smoke','t_truffle','s_mush','a_garlic','t_cress','peppercorn','t_horseradish','a_bgarlic','s_radish'],chicken:['peppercorn','brownbutter','t_sage','t_thyme','t_shallots','s_potato','s_lemon','s_mush','a_garlic'],lamb:['cherry','jus','chimi','a_pom','s_fig','s_potato','t_thyme','a_garlic'],octopus:['romesco','chimi','a_capers','s_lemon','s_potato','a_chili','t_smoke'],cod:['miso','dashi','s_radish','t_chives','a_bgarlic','t_roe','s_cucumber'],tuna:['dashi','orange','a_pearls','t_roe','s_radish','s_cucumber','a_seeds','s_citrus'],burrata:['pesto','tomato','t_basil','s_fig','a_oil','a_hazel','t_crumbs'],cauli:['romesco','brownbutter','a_capers','a_hazel','a_pom','t_crumbs','s_lemon'],ravioli:['brownbutter','parm','t_sage','a_hazel','t_parm','s_mush','t_crumbs']};
const HATES={scallops:['jus','t_parm','s_tomato','a_currant'],beef:['pea','t_dill','t_basil','s_citrus','s_cucumber','a_pearls'],duck:['t_dill','t_caviar','s_tomato','s_cucumber'],salmon:['carrot','t_parm','t_truffle','s_mush','a_garlic','t_pancetta'],shrimp:['pea','t_parm','t_truffle','a_currant','s_mush'],pasta:['t_caviar','t_dill','a_currant','s_carrots'],risotto:['t_dill','t_basil','a_currant','s_tomato'],soup:['t_caviar','t_gold','a_garlic','a_capers'],lobster:['pea','t_parm','t_smoke','a_chili','s_mush'],wagyu:['carrot','pea','t_basil','t_dill','s_tomato','s_kumquat','a_currant'],chicken:['a_currant','s_asparagus','t_gold'],lamb:['t_smoke','a_capers','s_asparagus'],octopus:['butter','t_gold','a_seeds','s_citrus'],cod:['s_mush','a_oil','t_smoke','s_lemon'],tuna:['a_garlic','t_smoke','a_oil','s_asparagus'],burrata:['t_pancetta','a_chili','s_radish','t_smoke'],cauli:['saffron','s_tomato','t_gold','a_seeds'],ravioli:['tomato','a_chili','s_asparagus','t_thyme']};
const FIGHTS=[['t_caviar','a_chili'],['t_caviar','s_kumquat'],['t_dill','orange'],['t_parm','s_citrus'],['t_parm','s_kumquat'],['t_truffle','s_citrus'],['t_truffle','tomato'],['t_truffle','a_pearls'],['a_currant','butter'],['a_currant','pesto'],['s_kumquat','butter'],['s_tomato','carrot'],['s_cucumber','jus'],['a_pearls','saffron'],['a_pearls','jus'],['t_basil','s_mush'],['a_garlic','s_citrus'],['a_chili','t_thyme'],['s_fig','t_dill'],['s_fig','chimi'],['t_roe','s_fig'],['t_roe','peppercorn'],['a_capers','cherry'],['a_capers','s_fig'],['s_lemon','peppercorn'],['s_lemon','miso'],['s_radish','brownbutter'],['s_radish','cherry'],['a_pom','brownbutter'],['a_pom','miso'],['a_bgarlic','s_lemon'],['a_bgarlic','pea'],['t_horseradish','carrot'],['t_horseradish','cherry'],['t_sage','miso'],['t_pancetta','miso'],['a_hazel','dashi']];
// combinations nobody would guess. need = everything that has to be on the plate
const SECRETS=[
  {id:'river',name:'Smoke on the river',need:{main:'salmon',cook:'hard',accent:'a_pearls'},hint:'Something torched that never should be, rescued by something bright from Japan.'},
  {id:'orchard',name:'The orchard',need:{main:'scallops',top:'t_smoke',side:'s_kumquat'},hint:'From the sea floor, with smoke and a small bitter fruit.'},
  {id:'butcher',name:'Butcher\u2019s garden',need:{main:'beef',sauce:'jus',accent:'a_currant',top:'t_cress'},hint:'Red meat, red wine, red berries, and one green thing.'},
  {id:'market',name:'Night market',need:{main:'duck',sauce:'orange',accent:'a_chili',side:'s_cucumber'},hint:'Duck and orange want heat, and then something cold.'},
  {id:'crumbs',name:'Poor man\u2019s parmesan',need:{main:'pasta',sauce:'pesto',top:'t_crouton',accent:'a_chili'},hint:'Yesterday\u2019s bread and a little fire, over something green and tangled.'},
  {id:'borscht',name:'Grandmother\u2019s borscht',need:{main:'soup',sauce:'beet',top:'t_dill'},hint:'A deep red bowl and the herb nobody puts on soup here.'},
  {id:'lantern',name:'Lantern soup',need:{main:'soup',sauce:'pumpkin',top:'t_parm',accent:'a_chili'},hint:'An orange bowl that likes cheese and trouble.'},
  {id:'monk',name:'The monk\u2019s supper',need:{main:'risotto',sauce:'saffron',side:'s_mush',accent:'a_currant'},hint:'Gold rice, forest floor, and a sour red bead.'},
  {id:'tide',name:'Low tide',need:{main:'scallops',sauce:'pea',top:'t_smoke',accent:'a_garlic'},hint:'Sweet green, sweet sea, and a bonfire on the beach.'},
  {id:'campfire',name:'Campfire shrimp',need:{main:'shrimp',cook:'hard',side:'s_carrots',accent:'a_chili'},hint:'Char it, and give it the sweetest root you have.'},
  {id:'sunday',name:'Sunday roast, undone',need:{main:'beef',cook:'hard',sauce:'carrot',top:'t_thyme',side:'s_mush'},hint:'Somebody\u2019s father always ruined the beef. Remember what was next to it?'},
  {id:'garden',name:'Late garden',need:{main:'pasta',sauce:'tomato',side:'s_asparagus',top:'t_smoke'},hint:'A red sauce, a green spear, and smoke instead of cheese.'},
  {id:'opera',name:'Opera night',need:{main:'lobster',sauce:'saffron',side:'s_citrus',top:'t_gold'},hint:'The richest thing in the sea wears gold and bitter fruit.'},
  {id:'izakaya',name:'Izakaya',need:{main:'wagyu',top:'t_smoke',side:'s_cucumber'},hint:'The best beef in the world wants salt, smoke and a cold crunch.'},
  {id:'goodbye',name:'Lamb by the fire',need:{main:'lamb',cook:'hard',side:'s_fig',top:'t_thyme'},hint:'Burn it on purpose, then forgive it with a dark fruit and a sprig of something.'},
  {id:'galicia',name:'Harbor at noon',need:{main:'octopus',cook:'gentle',side:'s_potato',accent:'a_chili'},hint:'Leave the grill cold. Eight arms, a potato, and something red that bites back.'},
  {id:'kyoto',name:'Winter in Kyoto',need:{main:'cod',sauce:'dashi',side:'s_mush',top:'t_chives'},hint:'White fish in a clear pond, with something from the forest floor.'},
  {id:'moon',name:'Red moon',need:{main:'tuna',accent:'a_bgarlic',side:'s_cucumber'},hint:'Raw and red, something cold and green, and a garlic gone black with age.'},
  {id:'apricot',name:'The torn letter',need:{main:'burrata',cook:'classic',side:'s_radish',accent:'a_chili'},hint:'Smoke something soft and white. Then be unkind to it, twice.'},
  {id:'bakery',name:'Behind the bakery',need:{main:'cauli',sauce:'brownbutter',top:'t_sage',accent:'a_capers'},hint:'The humblest steak, butter gone brown, and a crackling leaf.'},
  {id:'nonna',name:'Nonna\u2019s mistake',need:{main:'ravioli',cook:'hard',sauce:'tomato',top:'t_parm'},hint:'She dropped them in the wrong pan. The family never let her do it the right way again.'},
  {id:'coop',name:'Sunday at the coop',need:{main:'chicken',sauce:'romesco',side:'s_fig',top:'t_thyme'},hint:'A plain bird, a red sauce, and the purple fruit nobody gives to chickens.'}
];
const GRADES={market:{name:'Market',line:'Honest and cheap',mult:1,add:-3},farm:{name:'Farm',line:'Better flavor in the same dish',mult:1.5,add:4},prized:{name:'Prized',line:'The best there is, but every mistake counts a third more',mult:2.4,add:10},season:{name:'Exclusive',line:'Yours alone, this season only',mult:1.9,add:14}};

/* ---------- plates: each one changes how the food is received ---------- */
// up/down = which mains it helps or hurts. guests = how each kind of guest takes it
const PLATES={
  p_white:{name:'White porcelain',line:'Plain and clean. Suits anything.'},
  p_charcoal:{name:'Dark stoneware',line:'Food lovers like the drama.',guests:{food:3},},
  p_clay:{name:'Handmade clay',line:'Neighbors feel at home and pay a little more.',guests:{neighbors:5},pay:{neighbors:.10}},
  p_bowl:{name:'Deep bowl',line:'Sauces stay hot, so waiting hurts half as much. Awkward for anything you cut.',up:['pasta','risotto','ravioli','cod'],down:['beef','wagyu','lamb','chicken','duck','cauli'],n:4,warm:1,why:['It stayed hot to the last bite in the deep bowl.','It is hard to cut anything in a deep bowl.']},
  p_gold:{name:'Gold rim',line:'Impresses critics and couples. Neighbors find it fussy.',guests:{date:6,critic:6,neighbors:-3},glam:1},
  p_glass:{name:'Chilled glass',line:'Made for raw and cold food, best in summer. Hot food goes cold on it.',up:['tuna','burrata','salmon'],down:['beef','wagyu','lamb','chicken','duck','scallops','shrimp','pasta','risotto','ravioli','soup','cod','cauli','octopus','lobster'],n:5,why:['The chilled glass kept it cold and bright.','Hot food went cold on the chilled glass.']},
  p_copper:{name:'Copper pan',line:'Served at the table. Guests love it, but it slows the kitchen.',up:['chicken','lamb','duck','beef','cauli','octopus','wagyu'],down:['tuna','burrata','salmon','soup'],n:5,work:1.2,guests:{neighbors:2,date:3},why:['It arrived sizzling in a copper pan.','Cold food in a hot pan made no sense.']}
};
