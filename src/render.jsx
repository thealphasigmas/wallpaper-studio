import React from 'react'
import { renderToString } from 'react-dom/server'
import { App } from './site.jsx'
export { origin, pages, sitePath } from './content.js'

export function render(path) {
  return renderToString(<App path={path} />)
}
