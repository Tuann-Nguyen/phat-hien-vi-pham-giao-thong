"""Download a small, checksummed subset of one public Zenodo traffic record."""
from pathlib import Path
import hashlib
import json
import requests

ROOT=Path(__file__).resolve().parent.parent


def md5(path):
    digest=hashlib.md5()
    with Path(path).open('rb') as file:
        for block in iter(lambda:file.read(1024*1024),b''):digest.update(block)
    return digest.hexdigest()


def main():
    folder=ROOT/'data/raw/zenodo-14041920';folder.mkdir(parents=True,exist_ok=True)
    response=requests.get('https://zenodo.org/api/records/14041920',timeout=30);response.raise_for_status()
    record=response.json()
    (folder/'record.json').write_text(json.dumps(record,ensure_ascii=False,indent=2),encoding='utf-8')
    wanted={'rlr_occasions.mp4','2024-04-24 10-35-00.mp4','2024-11-04 12-00-31.mp4','video3.mp4'}
    downloaded=[]
    for entry in record['files']:
        if entry['key'] not in wanted:continue
        target=folder/entry['key'];expected=entry['checksum'].removeprefix('md5:')
        if not target.is_file() or md5(target)!=expected:
            partial=target.with_suffix('.mp4.part')
            with requests.get(entry['links']['self'],stream=True,timeout=(30,30)) as incoming:
                incoming.raise_for_status()
                with partial.open('wb') as output:
                    for block in incoming.iter_content(1024*1024):output.write(block)
            if md5(partial)!=expected:raise ValueError('Checksum mismatch: '+target.name)
            partial.replace(target)
        downloaded.append({'file':target.name,'bytes':target.stat().st_size,'md5':expected})
        print(json.dumps(downloaded[-1]),flush=True)
    if len(downloaded)!=len(wanted):raise ValueError('Source record lacks requested files')
    source={'dataset':record['metadata']['title'],'source_url':'https://zenodo.org/records/14041920',
            'license':record['metadata'].get('license'),'creators':record['metadata'].get('creators'),
            'downloaded_files':downloaded,'usage':'candidate real traffic clips; event labels and camera signal associations not yet independently verified'}
    (folder/'source.json').write_text(json.dumps(source,ensure_ascii=False,indent=2),encoding='utf-8')


if __name__=='__main__':main()
