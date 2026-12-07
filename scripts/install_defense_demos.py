"""Install locally reproducible demo inputs; retain source groups and prior pilots."""
import json,shutil,hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE=ROOT/'data/real-pilots'
RUN=ROOT/'output/Defense_Pair_20261130'
def main():
 manifest_path=BASE/'manifest.json';old=json.loads(manifest_path.read_text(encoding='utf8'))
 metadata=json.loads((ROOT/'output/Defense_Videos_20261130/manifest.json').read_text(encoding='utf8'))['clips']
 items=[]
 for key,pid,title,notice in [
  ('red-01-north-miami','defense-north-miami','Vượt đỏ · North Miami / xe xám, hai xe dừng','Xe xám vượt vạch khi đầu đèn hướng tiếp cận đang đỏ, hai xe cạnh bên dừng. Lượt YOLOv8s run35-v2 phát car #38 tại 4,705s; YOLOv8n bỏ sót. Cấu hình phát triển/demo, không phải test độc lập. Giữ logo ATS.'),
  ('wrong-01-m4','defense-m4','Ngược chiều · M4 / xe đỏ đối dòng xe tải','Xe đỏ chạy tiến về camera, đối dòng xe tải vàng trên cùng phần đường có dải phân cách. Lượt run35-v2: YOLOv8s car #4 tại 3,52s; YOLOv8n car #5 tại 2,28s. Giữ chữ Wales News. Cấu hình phát triển/demo, không phải test độc lập; cần người dùng duyệt.')]:
  row=next(r for r in metadata if r['id']==key)
  source=Path(row['file']);config=RUN/key/'camera-v1.json'
  assert source.is_file() and config.is_file()
  shutil.copy2(source,BASE/(pid+'.mp4'));shutil.copy2(config,BASE/(pid+'.config.json'))
  items.append(dict(id=pid,title=title,video=pid+'.mp4',config=pid+'.config.json',source_video_id=row['group'],source_clip=Path(row['source']).name,source_url=row['source_url'],credit=row['credit'],license='Media rights unverified; retain attribution; local academic review',prepared_sha256=row['sha256'],split='development_demo_not_independent_test',label_status='Visual review notes; not independently adjudicated temporal ground truth',review_required=True,preprocessing=row['transform'],source_time_offset_seconds=row.get('source_time_offset_seconds',0),notice=notice))
 for key,pid,title,notice in [
  ('red-02-west-miami','defense-west-miami','Vượt đỏ · West Miami / xe bạc qua xe dừng','Cảnh phát triển: xe bạc vượt vạch khi đèn đỏ. ROI v2 sửa đúng vị trí đèn; giữ lượt ROI lỗi để đối chiếu. Giữ logo ATS.'),
  ('red-03-aventura','defense-aventura','Vượt đỏ · Aventura / xe đỏ sẫm','Cảnh phát triển: xe đỏ sẫm vượt qua hai xe dừng. Bản s có cảnh báo, bản n bỏ sót; giữ cả hai kết quả. Giữ logo ATS.'),
  ('red-04-sarasota','defense-sarasota','Vượt đỏ · Sarasota / SUV xám','Cảnh phát triển: SUV xám cắt vạch dưới đèn đỏ, xe bán tải đi ngang. Cần xem đúng xe và hướng đèn; giữ logo ATS.'),
  ('wrong-02-divided-road','defense-divided-road','Ngược chiều · Đường phân cách / SUV tối màu','Cảnh phát triển SO-TAD 50: SUV đi về camera trái hướng mũi tên ở cùng phần đường. Vùng v2 sửa biên dải phân cách; cần rà cảnh báo sau va chạm và ID mới. Nguồn 640×480, không phải HD.')]:
  row=next(r for r in metadata if r['id']==key)
  source=Path(row['file']);config=ROOT/'configs'/(pid+'.json')
  if not source.is_file() or not config.is_file():raise FileNotFoundError(f'Missing demo media/config: {pid}')
  shutil.copy2(source,BASE/(pid+'.mp4'));shutil.copy2(config,BASE/(pid+'.config.json'))
  items.append(dict(id=pid,title=title,video=pid+'.mp4',config=pid+'.config.json',source_video_id=row['group'],source_clip=Path(row['source']).name,source_url=row['source_url'],credit=row['credit'],license='Media rights unverified; retain attribution; local academic review',prepared_sha256=row['sha256'],split='development_demo_not_independent_test',label_status='Visual review before model inference; not held-out event test',review_required=True,preprocessing=row['transform'],source_time_offset_seconds=row.get('source_time_offset_seconds',0),notice=notice))
 manifest_path.write_text(json.dumps(items+[r for r in old if r['id'] not in {x['id'] for x in items}],ensure_ascii=False,indent=2)+'\n',encoding='utf8')
 print(json.dumps([r['id'] for r in items]))
if __name__=='__main__':main()
