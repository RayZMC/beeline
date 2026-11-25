import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import App from './App'

const container = document.getElementById('root')
if (!container) {
  throw new Error('The page needs an element with id="root" to display Beeline.')
}

createRoot(container).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
