import test from 'node:test';
import assert from 'node:assert/strict';
import {features,parsePR,analyzePR,score} from './risk.mjs';
const at='2026-12-04T00:00:00Z';
const h=[{conclusion:'failure',updated_at:'2026-12-05T00:00:00Z'},{conclusion:'success',updated_at:'2026-12-03T00:00:00Z'},{conclusion:'failure',updated_at:'2026-12-02T00:00:00Z',run_attempt:2}];
test('future and reruns excluded; insufficient history is conservative',()=>{const x=features(h,at,'pull_request','feature/demo');assert.equal(x.prior_runs,1);assert.equal(x.last_failed,0);assert.equal(score({version:'test'},x).extra_tests,true)});
test('only valid GitHub PR URLs',()=>{assert.deepEqual(parsePR('https://github.com/a/b/pull/12'),{owner:'a',repo:'b',pr:12});assert.throws(()=>parsePR('https://example.org/a/b/pull/12'));assert.throws(()=>parsePR('https://github.com/a/b/pull/0'))});
test('current build is not used as predictor',async()=>{const p={head:{sha:'abc',ref:'feature/demo'},changed_files:1};const current={name:'GirGit CI',workflow_id:1,head_sha:'abc',event:'pull_request',created_at:at,updated_at:'2026-12-04T00:01:00Z',conclusion:'failure'};const d=await analyzePR('https://github.com/a/b/pull/1',{version:'test'},async path=>path.includes('/pulls/')?p:{workflow_runs:[current,{...h[1],workflow_id:1}]});assert.equal(d.actual_ci,'failure');assert.equal(d.features.prior_runs,1);assert.equal(d.risk,null)});
