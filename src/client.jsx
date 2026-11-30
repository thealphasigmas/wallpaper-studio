import React from 'react'
import { createRoot, hydrateRoot } from 'react-dom/client'
import { App } from './site.jsx'
import { getPath, pages } from './content.js'
import './styles.css'

const path = getPath(window.location.pathname)
const page = pages[path]
if (page) document.title = page.title

const root = document.querySelector('#root')
const application = <App path={path} />

if (root.childElementCount) {
  hydrateRoot(root, application)
} else {
  createRoot(root).render(application)
}
