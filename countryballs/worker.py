import datetime as dt,json,os,pathlib,subprocess,sys
from zoneinfo import ZoneInfo
from studio import render
ROOT=pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
QUEUE=sorted((ROOT/'countryballs'/'episodes').glob('*.json'))
LEDGER=ROOT/'runtime'/'countryballs-jobs.json'
OUT=ROOT/'countryballs-output'
CHANNEL='UC7hr7lKI2SWe6e9rw1WJXjw'
def save(records):
 LEDGER.parent.mkdir(exist_ok=True);LEDGER.write_text(json.dumps(records,indent=2))
 for cmd in (['git','add',str(LEDGER)],['git','-c','user.name=github-actions[bot]','-c','user.email=41898282+github-actions[bot]@users.noreply.github.com','commit','-m','Countryballs upload state'],['git','push','origin','HEAD']):
  subprocess.run(cmd,cwd=ROOT,check=True)
def main():
 mode=sys.argv[1] if len(sys.argv)>1 else 'preview'
 records=json.loads(LEDGER.read_text()) if LEDGER.exists() else {}
 episodes=[json.loads(x.read_text(encoding='utf8')) for x in QUEUE]
 if mode=='preview':
  render(episodes[0],OUT/'preview.mp4');return
 if mode!='publish' or os.environ.get('COUNTRYBALLS_ENABLED')!='true':raise SystemExit('Publishing is disabled.')
 if any(r['status']=='uploading' for r in records.values()):raise SystemExit('Uncertain upload: check Studio and ledger before retrying.')
 slot=dt.datetime.now(ZoneInfo('Europe/Istanbul')).strftime('%Y-%m-%d')+'T'+os.environ.get('SLOT','12:00')
 if slot in records:return
 used={r['episode'] for r in records.values()}
 ep=next((x for x in episodes if x['id'] not in used),None)
 if not ep:print('Queue exhausted. Add new original episode JSON files.');return
 from google.oauth2.credentials import Credentials
 from google.auth.transport.requests import Request
 from googleapiclient.discovery import build
 from googleapiclient.http import MediaFileUpload
 raw=os.environ.get('YOUTUBE_OAUTH_JSON')
 if not raw:raise SystemExit('Missing separate Google OAuth secret.')
 scopes=['https://www.googleapis.com/auth/youtube.upload','https://www.googleapis.com/auth/youtube.readonly']
 creds=Credentials.from_authorized_user_info(json.loads(raw),scopes)
 if not creds.valid:creds.refresh(Request())
 api=build('youtube','v3',credentials=creds,cache_discovery=False)
 channels=api.channels().list(part='id',mine=True).execute().get('items',[])
 if not any(x['id']==CHANNEL for x in channels):raise SystemExit('Incorrect YouTube channel.')
 privacy=os.environ.get('COUNTRYBALLS_PRIVACY','private')
 if privacy not in ('private','unlisted','public'):raise SystemExit('Invalid privacy.')
 path=OUT/(ep['id']+'.mp4');render(ep,path)
 records[slot]={'episode':ep['id'],'status':'uploading'};save(records)
 req=api.videos().insert(part='snippet,status',body={'snippet':{'title':ep['title'],'description':ep['description'],'tags':ep['tags'],'categoryId':'27','defaultLanguage':'tr','defaultAudioLanguage':'tr'},'status':{'privacyStatus':privacy,'selfDeclaredMadeForKids':False}},media_body=MediaFileUpload(str(path),mimetype='video/mp4',resumable=True))
 result=None
 while result is None:_,result=req.next_chunk(num_retries=0)
 if not result.get('id'):raise RuntimeError('No video ID returned')
 records[slot].update(status='uploaded',video_id=result['id']);save(records)
 print('Uploaded: https://www.youtube.com/watch?v='+result['id'])
if __name__=='__main__':main()
