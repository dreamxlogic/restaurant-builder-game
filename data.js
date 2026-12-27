// Everything the game offers: styles, colors, room pieces, ingredients, guests.
const STYLES={
  velvet:{name:'Moody burgundy',line:'Low light, velvet and an arched bar',table:'linen',wb:[.88,1,1.26],base:[1,.72,1.3,1.8],share:[.10,.60,.14,.16],time:'night',wall:'burgundy',floor:'oakdark',wood:'walnut',metal:'brass',lux:'check',pend:['Glass globes','Brass domes','Ring chandelier'],decor:['Arched mirrors','Large paintings','Gilt gallery']},
  airy:{name:'Bright and airy',line:'Daylight, handmade tile and pale oak',table:'oak',wb:[.98,1,1.04],base:[1.35,1.2,1.25,1.5],share:[.74,.10,.11,.05],time:'day',wall:'chalk',floor:'honey',wood:'oak',metal:'brass',lux:'oakpale',pend:['Paper lanterns','White cones','Woven rattan'],decor:['Round mirrors','Soft prints','Ceramic plates']},
  bistro:{name:'Warm bistro',line:'Golden light, tin ceiling and a busy bar',table:'marble',wb:[.90,1,1.22],base:[1.35,.85,1.3,1.8],share:[.44,.32,.12,.12],time:'dusk',wall:'straw',floor:'honey',wood:'cherry',metal:'brass',lux:'cement',pend:['Brass domes','Globe clusters','Schoolhouse glass'],decor:['Gallery wall','Chalkboards','Arched mirrors']}
};
const C=(id,name,hex)=>({id,name,hex});
const SEATS=[C('ivory','Ivory','#efe8dc'),C('blush','Blush','#cf9f90'),C('cognac','Cognac','#8d5733'),C('rust','Rust','#9c4a2c'),C('bordeaux','Bordeaux','#74303a'),C('ochre','Ochre','#c08f3b'),C('sage','Sage','#98a288'),C('forest','Forest','#3f5a49'),C('teal','Teal','#2f5f66'),C('ink','Ink','#2f4a68'),C('plum','Plum','#5b3a52'),C('charcoal','Charcoal','#454341')];
const COLORS={
  wall:[C('chalk','Chalk','#f3f0ea'),C('straw','Straw','#e6d2ac'),C('blush','Blush','#dfb9a8'),C('clay','Clay','#b5694c'),C('sage','Sage','#a9b59a'),C('forest','Forest','#3b5344'),C('teal','Teal','#2c5558'),C('ink','Ink','#2c3f56'),C('mist','Mist','#b9c6cb'),C('plum','Plum','#54364a'),C('burgundy','Burgundy','#6c2833'),C('soot','Soot','#33302e')],
  chair:SEATS,banq:SEATS,
  linen:[C('white','White','#f8f5ef'),C('oat','Oat','#dccbb0'),C('blush','Blush','#e6c0b4'),C('sage','Sage','#b5c0a6'),C('ink','Ink','#4b5f78'),C('rust','Rust','#a65f42')],
  wood:[C('ash','Pale ash','#e2cfae'),C('oak','Oak','#cbb08a'),C('honey','Honey','#a87a4c'),C('cherry','Cherry','#75452e'),C('walnut','Walnut','#4a3325'),C('ebony','Ebony','#26211e'),C('forest','Painted green','#3d5546'),C('ink','Painted navy','#2d4058')],
  metal:[C('brass','Brass','#cfa257'),C('copper','Copper','#c67f58'),C('nickel','Nickel','#c9c8c4'),C('black','Black iron','#3a3836')]
};
// floors, rugs and wallpapers are laid by the shader. size = metres before the pattern repeats, turn = degrees, matte = how blurred its reflection is, lux = what it adds to the room
const F=(id,name,cost,lux,size,turn,matte)=>({id,name,cost,lux,size,turn,matte});
const FLOORS=[F('honey','Honey oak boards',900,1,2.4,90,.85),F('oakpale','Pale herringbone',1400,4,2.4,45,.9),F('oakdark','Dark herringbone',1400,3,2.4,45,.55),F('walnut','Walnut parquet',2000,6,2.4,0,.45),F('terrazzo','Terrazzo',1300,4,1.2,0,.3),F('cement','Patterned tile',1500,5,1.6,0,1),F('hex','Flower mosaic',1600,5,1.05,0,.35),F('check','Checkered marble',2200,7,2.4,45,.08),F('verde','Green marble',2400,7,2.4,45,.08),F('carrara','White marble and brass',2600,7,2.4,0,.05)];
const G_=(id,name,cost,lux)=>({id,name,cost,lux});
const RUGS=[G_('none','No rug',0,0),G_('jute','Jute',300,2),G_('red','Vintage red',700,4),G_('blue','Vintage blue',700,4),G_('sage','Vintage sage',700,4)];
const PAPERS=[G_('plain','Smooth paint',0,0),G_('lime','Limewash',400,2),G_('grass','Grasscloth',500,3),G_('stripe','Fine stripe',500,3),G_('botanic','Botanical',700,4),G_('deco','Deco fans',700,4),G_('damask','Damask',700,4)];
const TIMES=[['day','Day'],['dusk','Golden hour'],['night','Night']];
// each tab holds one or two choices. crop = the part of the room used for its small pictures
const CATS=[
  {id:'wall',name:'Walls',parts:[{id:'wall',name:'Paint',cost:350,crop:[.10,.13,.17,.30]},{id:'paper',name:'Wall finish',list:PAPERS,pic:'wp'}]},
  {id:'floor',name:'Floor',parts:[{id:'floor',name:'Floor',list:FLOORS,pic:'fl'},{id:'rug',name:'Rug',list:RUGS,pic:'rug'}]},
  {id:'chair',name:'Chairs',parts:[{id:'chair',cost:700,crop:[.49,.66,.18,.32]}]},
  {id:'banq',name:'Bench and stools',parts:[{id:'banq',cost:450,crop:[.0,.42,.17,.24]}]},
  {id:'linen',name:'Tablecloths',parts:[{id:'linen',cost:200,crop:[.38,.55,.22,.33]}]},
  {id:'wood',name:'Wood and metal',parts:[{id:'wood',name:'Wood',cost:400,crop:[.27,.42,.20,.24],crops:{airy:[.49,.64,.20,.30],bistro:[.27,.30,.20,.30]}},{id:'metal',name:'Metal',cost:250,crop:[.30,.50,.12,.22]}]},
  {id:'pend',name:'Lamps',parts:[{id:'pend',cost:900,crop:[.38,.0,.26,.34],swap:1}]},
  {id:'light',name:'Lighting',parts:[]},
  {id:'decor',name:'Wall art',parts:[{id:'decor',cost:600,crop:[.0,.09,.17,.38],swap:1}]},
  {id:'extra',name:'Greenery',parts:[{id:'extra',cost:500,crop:[.62,.33,.20,.32],swap:1,names:['Leafy plants','Olive trees','Blossom branches']}]}
];
const PARTS=Object.fromEntries(CATS.flatMap(c=>c.parts.map(p=>[p.id,{...p,cat:c.id,name:p.name||c.name}])));
// Four live light sources. Values run 0 to 1, and .65 is how the room was photographed.
const LIGHTS=['Window light','Lamps','Bar lights','Candles'],LIGHT0=[.65,.65,.65,.65];
const MOODS=[['Lunch',[.80,.60,.6,.2],'day'],['Golden hour',[.78,.5,.68,.72],'dusk'],['Candlelit',[.45,.30,.55,.95],'night'],['Late bar',[.3,.14,.95,.6],'night']];
const GUESTS={
  neighbors:{name:'Neighbors',many:'Neighbors',wants:'Rich or sweet comfort food at a fair price',glow:{Bright:3,Balanced:3,Dark:-6},price:1.4},
  date:{name:'A couple',many:'Couples',wants:'Something rich or glamorous, in a soft light',glow:{Intimate:7,Balanced:1,Bright:-4,Glaring:-8},price:.7},
  veg:{name:'Vegetarians',many:'Vegetarians',wants:'No meat or fish. Sharp or crunchy, if you can',need:'veg',glow:{Glaring:-4},price:1},
  light:{name:'Light eaters',many:'Light eaters',wants:'Sharp and crunchy, never heavy',glow:{Bright:5,Balanced:2,Dark:-6},price:1},
  food:{name:'Food lovers',many:'Food lovers',wants:'A dish that really works, or something they\u2019ve never had',glow:{},price:.5}
};
// Three different mains from one kitchen tradition make it the restaurant's signature cuisine.
const CUISINES={
  french:{name:'French',mains:['duck','beef','scallops','soup','wagyu','chicken','lamb'],draws:'date',who:'Couples'},
  coastal:{name:'Coastal',mains:['salmon','shrimp','scallops','lobster','octopus'],draws:'light',who:'Light eaters'},
  italian:{name:'Italian',mains:['pasta','risotto','shrimp','beef','burrata','ravioli'],draws:'neighbors',who:'Neighbors'},
  garden:{name:'Garden',mains:['soup','risotto','pasta','burrata','cauli','ravioli'],draws:'veg',who:'Vegetarians'},
  japanese:{name:'Japanese',mains:['cod','tuna','salmon','wagyu'],draws:'food',who:'Food lovers'}
},MENU_MAX=6,MENU_ALL=16;
const SECOND={cash:4000,stars:4};
