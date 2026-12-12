function check(s) {
  const k = [@KEY@];
  const t = "@TARGET@";
  return s.split('').map((c, i) => (c.charCodeAt(0) ^ k[i % k.length] ^ i).toString(16).padStart(2, '0')).join('') === t;
}
