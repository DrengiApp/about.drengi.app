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
