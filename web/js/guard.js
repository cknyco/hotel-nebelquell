/** One broken thing must not end the night. guard(what, work) does the work; if it throws, the fault is written into the console, once and not in every
 *  frame, and whatever comes after it goes on. Returns what the work returns, or undefined. */
export function createGuard(log = console.error) {
  const known = new Set();
  return (what, work) => {
    try { return work(); } catch (error) {
      const fault = `${what}: ${error?.message}`;
      if (known.has(fault)) return undefined;
      known.add(fault);
      log(fault, error);
    }
    return undefined;
  };
}
