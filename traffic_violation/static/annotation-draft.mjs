/* Validate local annotation drafts before restoring them into a source video. */
export function validateDraft(data,currentSource,currentDuration){
  const finite=v=>typeof v==='number'&&Number.isFinite(v);
  if(!data||typeof data!=='object'||!currentSource||!finite(currentDuration)||currentDuration<=0)
    throw Error('Mở video và chờ đọc thời lượng trước khi khôi phục.');
  if(typeof data.video_id!=='string'||!data.video_id.trim()||data.video_id.length>160||
     typeof data.annotator!=='string'||data.annotator.length>160||
     data.position_convention!=='normalized_bottom_center'||typeof data.reviewed_full_video!=='boolean'||
     !finite(data.duration_seconds)||Math.abs(data.duration_seconds-currentDuration)>.1||
     !Array.isArray(data.events)||data.events.length>10000)
    throw Error('Bản nháp sai cấu trúc hoặc không khớp thời lượng video.');
  const saved=data.source;
  if(!saved||typeof saved!=='object')throw Error('Bản nháp thiếu thông tin video nguồn.');
  if(currentSource.prepared_sha256){
    if(saved.prepared_sha256!==currentSource.prepared_sha256||saved.video_id!==currentSource.video_id||data.video_id!==currentSource.video_id)
      throw Error('Bản nháp thuộc video nguồn khác (ID/hash không khớp).');
  }else{
    if(!currentSource.filename||!finite(currentSource.size)||!finite(currentSource.last_modified)||
       saved.filename!==currentSource.filename||saved.size!==currentSource.size||saved.last_modified!==currentSource.last_modified)
      throw Error('Bản nháp không khớp tên/kích thước/ngày sửa của tệp video local.');
  }
  const events=data.events.map((event,index)=>{
    if(!event||event.video_id!==data.video_id||!['red_light','wrong_way'].includes(event.kind)||
       !finite(event.timestamp)||event.timestamp<0||event.timestamp>currentDuration||
       !Array.isArray(event.position)||event.position.length!==2||event.position.some(v=>!finite(v)||v<0||v>1)||
       !['verified','uncertain'].includes(event.certainty)||typeof event.note!=='string'||!event.note.trim()||event.note.length>5000)
      throw Error(`Nhãn ${index+1} trong bản nháp không hợp lệ.`);
    return {video_id:event.video_id,kind:event.kind,timestamp:event.timestamp,position:[...event.position],certainty:event.certainty,note:event.note};
  });
  // Keep only known fields; draft data never becomes executable HTML.
  return {video_id:data.video_id,annotator:data.annotator,reviewed_full_video:data.reviewed_full_video,events};
}
