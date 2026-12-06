// Intentionally deterministic: never interpret arbitrary user input as executable code.
export const INITIAL_STATE = Object.freeze({ brightness: 1, accent: 'gold', factsOpen: true });

export function parseCommand(raw) {
  const text = String(raw ?? '').toLowerCase().trim().replace(/[.!?]/g, '');
  if (/^(undo|go back|revert)( please)?$/.test(text)) return 'undo';
  if (/^(reset|reset scene|start over)( please)?$/.test(text)) return 'reset';
  if (/\b(brighter|brighten|more light|increase light)\b/.test(text)) return 'brighter';
  if (/\b(darker|dim|less light|decrease light)\b/.test(text)) return 'darker';
  if (/\b(moss|green|forest)\b/.test(text)) return 'moss';
  if (/\b(gold|golden|amber)\b/.test(text)) return 'gold';
  if (/\b(hide|close)\b/.test(text) && /\b(facts|monograph|plant)\b/.test(text)) return 'hide-facts';
  if (/\b(facts|monograph|chamomile|plant)\b/.test(text)) return 'show-facts';
  return null;
}

export function nextState(state, command) {
  switch (command) {
    case 'brighter': return { ...state, brightness: Math.min(2, Math.round((state.brightness + 0.2) * 100) / 100) };
    case 'darker': return { ...state, brightness: Math.max(0.2, Math.round((state.brightness - 0.2) * 100) / 100) };
    case 'moss': return { ...state, accent: 'moss' };
    case 'gold': return { ...state, accent: 'gold' };
    case 'hide-facts': return { ...state, factsOpen: false };
    case 'show-facts': return { ...state, factsOpen: true };
    case 'reset': return { ...INITIAL_STATE };
    default: return { ...state };
  }
}
