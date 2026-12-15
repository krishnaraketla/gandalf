// Describe one control. Runs in the page; the result becomes a Control.
el => ({
  tag: el.tagName.toLowerCase(),
  type: el.getAttribute('type') || '',
  role: el.getAttribute('role') || '',
  name: (el.getAttribute('aria-label') || el.labels?.[0]?.innerText || el.placeholder || el.innerText || el.value || '')
    .trim().replace(/\s+/g, ' ').slice(0, 80),
  href: el.href || '',
  field: el.getAttribute('name') || '',
  testid: el.dataset.testid || '',
  id: el.id,
  in_form: !!el.form,
  form_method: el.form ? (el.form.getAttribute('method') || 'get').toLowerCase() : '',
  form_action: el.form ? new URL(el.form.getAttribute('action') || '', location.href).href : '',
})
