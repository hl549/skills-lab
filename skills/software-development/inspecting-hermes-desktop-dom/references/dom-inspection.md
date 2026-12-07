# Small read-only DOM projections

Run these expressions through the selected target's inspected CDP client. Selector names are examples: discover the actual current data-slot first. Preserve a null/missing-node result rather than calling getComputedStyle on null.

```js
JSON.stringify({
  radius: getComputedStyle(document.documentElement)
    .getPropertyValue('--radius-scalar').trim(),
  slotCount: document.querySelectorAll('[data-slot]').length,
  composer: !!document.querySelector('[data-slot="composer-rich-input"]')
})
```

```js
(() => {
  const el = document.querySelector('[data-slot="aui_assistant-message-root"] a');
  if (!el) return {found: false};
  const style = getComputedStyle(el);
  const box = el.getBoundingClientRect();
  const parents = [];
  let node = el;
  while ((node = node.parentElement) && parents.length < 6) parents.push(node.className);
  return {found: true, ownClasses: el.className, weight: style.fontWeight,
    padding: style.padding, box: {x: box.x, y: box.y, width: box.width, height: box.height}, parents};
})()
```

Use actual matched CSS rules to distinguish inheritance from a direct selector or plugin stylesheet (for example typography prose rules). Validate the shared rule before changing individual components. Vite DEV behavior and repository wrappers are version-specific; inspect the compiled/runtime environment instead of relying on an old note. Console Runtime/Log events require the client's documented subscriptions and bounded capture; a one-shot evaluation does not retrieve all prior console history.
