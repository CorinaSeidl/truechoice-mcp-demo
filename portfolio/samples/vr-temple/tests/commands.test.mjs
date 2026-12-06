import test from 'node:test';
import assert from 'node:assert/strict';
import { parseCommand, nextState, INITIAL_STATE } from '../src/commands.mjs';
test('whitelisted phrases resolve to commands', () => {
  assert.equal(parseCommand('Please make it brighter'), 'brighter');
  assert.equal(parseCommand('Use moss green'), 'moss');
  assert.equal(parseCommand('Show plant facts'), 'show-facts');
  assert.equal(parseCommand('Hide the monograph'), 'hide-facts');
  assert.equal(parseCommand('Undo'), 'undo');
  assert.equal(parseCommand('reset scene'), 'reset');
});
test('untrusted prompts are not executable commands', () => {
  assert.equal(parseCommand('delete every file'), null);
  assert.equal(parseCommand('publish the website'), null);
  assert.equal(parseCommand('npm install whatever'), null);
});
test('brightness clamps and original state is immutable', () => {
  let state={...INITIAL_STATE};
  for (let i=0;i<20;i++) state=nextState(state,'brighter');
  assert.equal(state.brightness,2);
  for (let i=0;i<20;i++) state=nextState(state,'darker');
  assert.equal(state.brightness,0.2);
  assert.equal(INITIAL_STATE.brightness,1);
});
test('color, facts, reset are reversible state transitions',()=>{
  let s=nextState(INITIAL_STATE,'moss');
  s=nextState(s,'hide-facts');
  assert.deepEqual(s,{brightness:1,accent:'moss',factsOpen:false});
  assert.deepEqual(nextState(s,'reset'),INITIAL_STATE);
});
