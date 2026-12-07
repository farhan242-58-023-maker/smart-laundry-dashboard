import pandas as pd, json, re, sys
from pathlib import Path
from plotly.offline import get_plotlyjs
src=Path(sys.argv[1]) if len(sys.argv)>1 else Path('/content/drive/MyDrive/SMART LAUNDRY FOR SMART STUDENT/Smart Laundry Survey Responses - Form Responses 1 (1).csv')
out=Path(sys.argv[2]) if len(sys.argv)>2 else src.parent/'Smart_Laundry_Advanced_Dashboard.html'
d=pd.read_csv(src,encoding='utf-8-sig'); raw=len(d); d=d.drop_duplicates(); duplicates=raw-len(d)
keys=['timestamp','consent','student','accommodation','gender','university','budget','method','frequency','time','availability','problems','disruption','interest','service','study','expense','wtp','payment','features','likelihood','suggestions']
rename={c:keys[int(re.match(r'^\s*(\d+)\.',c).group(1))] for c in d if re.match(r'^\s*(\d+)\.',c)}; d=d.rename(columns=rename); assert all(k in d for k in keys[1:]), 'Missing survey columns'
def clean(v): return re.split(r'\s*/\s*(?=[\u0980-\u09ff])',str(v).strip(),maxsplit=1)[0].strip() if pd.notna(v) else ''
for k in keys[1:]:
 if k not in ['university','suggestions','problems','features']: d[k]=d[k].map(clean)
for k in ['problems','features']: d[k]=d[k].map(lambda v:list(dict.fromkeys(clean(s) for s in str(v).split(',') if clean(s))) if pd.notna(v) else [])
cons=d.consent.str.casefold().eq('yes'); stu=d.student.str.casefold().eq('yes'); acc=d.accommodation.str.contains(r'\bhall\b|hostel|\bmess\b|rent',case=False,regex=True)
meta={'raw':raw,'duplicates':duplicates,'noConsent':int((~cons).sum()),'nonstudent':int((cons&~stu).sum()),'outside':int((cons&stu&~acc).sum())}; d=d[cons&stu&acc].copy()
alias={'diu':'Daffodil International University','dlu':'Daffodil International University','deffodil international university':'Daffodil International University','baust':'Bangladesh Army University of Science and Technology','jashore science and technology university':'Jashore University of Science and Technology','jashore university of science and technology':'Jashore University of Science and Technology'}
d['university']=d.university.fillna('').str.strip().map(lambda s:alias.get(s.casefold(),s.title() if s and not s.isupper() else s))
d['university']=d.university.replace({'Daffodil International University':'Daffodil International University'})
# Omit timestamps and free-text suggestions from the embedded dashboard for privacy.
cols=keys[3:21]; records=d[cols].to_dict('records'); meta['eligible']=len(d)
html=Path(__file__).with_name('laundry_dashboard_template.html').read_text(); payload=json.dumps({'rows':records,'meta':meta},ensure_ascii=False).replace('<','\\u003c'); out.write_text(html.replace('/*PLOTLY_LIBRARY*/',get_plotlyjs()).replace('/*DATA_PAYLOAD*/',payload),encoding='utf-8'); print(meta); print(out)
