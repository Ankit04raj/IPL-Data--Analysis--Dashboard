"""Build compact regional basemap from Natural Earth public-domain GeoJSON.
City locations are approximate city-center coordinates, not stadium geocodes.
"""
import json,sys
from pathlib import Path
doc=json.load(open(sys.argv[1]))
coords={'Mumbai':[72.88,19.08],'Navi Mumbai':[73.02,19.03],'Kolkata':[88.36,22.57],'Delhi':[77.21,28.61],'Chennai':[80.27,13.08],'Hyderabad':[78.49,17.39],'Jaipur':[75.79,26.91],'Bengaluru':[77.59,12.97],'Chandigarh':[76.78,30.73],'Ahmedabad':[72.57,23.02],'Pune':[73.86,18.52],'Lucknow':[80.95,26.85],'Dharamsala':[76.32,32.22],'Visakhapatnam':[83.22,17.69],'Rajkot':[70.80,22.30],'Indore':[75.86,22.72],'Mohali':[76.72,30.70],'Raipur':[81.63,21.25],'Guwahati':[91.74,26.14],'New Chandigarh':[76.74,30.83],'Ranchi':[85.31,23.34],'Cuttack':[85.88,20.46],'Kochi':[76.27,9.93],'Kanpur':[80.33,26.45],'Nagpur':[79.09,21.15],'Abu Dhabi':[54.37,24.45],'Dubai':[55.27,25.20],'Sharjah':[55.41,25.35],'Durban':[31.02,-29.86],'Centurion':[28.19,-25.86],'Johannesburg':[28.05,-26.20],'Port Elizabeth':[25.60,-33.96],'Cape Town':[18.42,-33.93],'Kimberley':[24.77,-28.74],'East London':[27.91,-33.02],'Bloemfontein':[26.21,-29.12]}
out={}
regions={'India':([66,6,99,37],['India','Pakistan','Nepal','Bhutan','Bangladesh','Sri Lanka','Myanmar']),'UAE':([51,22,57,26.5],['United Arab Emirates','Oman','Saudi Arabia']),'South Africa':([16,-36,34,-21],['South Africa','Lesotho','Eswatini','Namibia','Botswana','Mozambique','Zimbabwe'])}
for name,(bounds,names) in regions.items():
    polygons=[]
    for f in doc['features']:
        if f['properties'].get('ADMIN') not in names:continue
        g=f['geometry']; pp=g['coordinates'] if g['type']=='MultiPolygon' else [g['coordinates']]
        polygons.extend([[ [round(a,3),round(b,3)] for a,b in ring] for p in pp for ring in p[:1]])
    out[name]={'bounds':bounds,'polygons':polygons,'cities':{k:v for k,v in coords.items() if bounds[0]<=v[0]<=bounds[2] and bounds[1]<=v[1]<=bounds[3]}}
(Path(__file__).parent/'docs'/'geo.js').write_text('window.IPL_GEO='+json.dumps(out,separators=(',',':'))+';\n')
