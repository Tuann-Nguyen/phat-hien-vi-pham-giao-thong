import test from 'node:test';
import assert from 'node:assert/strict';
import {validateDraft} from '../traffic_violation/static/annotation-draft.mjs';
const source={video_id:'pilot',prepared_sha256:'hash'};
function draft(){return{source:{...source},video_id:'pilot',annotator:'Người kiểm thử',duration_seconds:17,
  position_convention:'normalized_bottom_center',reviewed_full_video:false,
  events:[{video_id:'pilot',kind:'wrong_way',timestamp:1.5,position:[.3,.6],certainty:'uncertain',note:'Chưa rõ hướng; dữ liệu nhân tạo kiểm thử'}]}}
test('roundtrip keeps uncertain annotations without converting to verified',()=>{
  const d=draft(),r=validateDraft(d,source,17);assert.equal(r.events[0].certainty,'uncertain');assert.equal(r.reviewed_full_video,false);
  r.events[0].position[0]=.9;assert.equal(d.events[0].position[0],.3);
});
test('reject mismatched pilot identity/hash and duration',()=>{
  for(const changed of [{...source,prepared_sha256:'other'},{...source,video_id:'different'}])assert.throws(()=>validateDraft(draft(),changed,17));
  assert.throws(()=>validateDraft(draft(),source,18));
});
test('local file requires matching name, size, modification and duration',()=>{
  const d=draft();d.source={filename:'clip.mp4',size:123,last_modified:50};
  assert.equal(validateDraft(d,d.source,17).events.length,1);
  assert.throws(()=>validateDraft(d,{...d.source,size:124},17));
  assert.throws(()=>validateDraft(d,{},17));
});
test('reject mixed IDs, unknown kind, nonfinite times, positions and missing evidence',()=>{
  for(const change of [{video_id:'other'},{kind:'speed'},{timestamp:NaN},{timestamp:18},{position:[-1,.5]},
                       {position:['.5',.5]},{certainty:'auto'},{note:''}]){
    const d=draft();Object.assign(d.events[0],change);assert.throws(()=>validateDraft(d,source,17));
  }
});
test('empty full-video negative draft is retained without inventing events',()=>{
  const d=draft();d.events=[];d.reviewed_full_video=true;
  assert.deepEqual(validateDraft(d,source,17).events,[]);
});
