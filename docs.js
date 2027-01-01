const chapters = document.querySelector('#chapters')
const toggle = document.querySelector('.chapters button')
toggle.hidden = false
toggle.addEventListener('click', () => {
  toggle.setAttribute('aria-expanded', toggle.getAttribute('aria-expanded') === 'false')
})
document.querySelector('.chapters').addEventListener('keydown', event => {
  if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
    toggle.setAttribute('aria-expanded', 'false')
    toggle.focus()
  }
})

const current = chapters.querySelector('[aria-current]')
new ResizeObserver(() => {
  if (!current || !chapters.clientHeight) return
  if (current.offsetTop + current.offsetHeight > chapters.clientHeight + chapters.scrollTop ||
      current.offsetTop < chapters.scrollTop) {
    chapters.scrollTop = current.offsetTop - chapters.clientHeight / 2
  }
}).observe(chapters)

for (const img of document.querySelectorAll('.screen source + img')) {
  const link = img.closest('a')
  const sync = () => { if (img.currentSrc) link.href = img.currentSrc }
  img.addEventListener('load', sync)
  sync()
}

const copyPrompt = document.querySelector('.prompt button')
if (copyPrompt && navigator.clipboard?.writeText) {
  copyPrompt.hidden = false
  copyPrompt.addEventListener('click', async () => {
    const prompt = document.getElementById(copyPrompt.getAttribute('aria-controls'))
    const status = document.querySelector('.prompt [role="status"]')
    try {
      await navigator.clipboard.writeText(prompt.textContent)
      status.textContent = 'Скопировано'
    } catch {
      status.textContent = 'Выдели текст ниже и скопируй вручную.'
    }
  })
}
