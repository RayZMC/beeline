import Header from './components/Header'
import TransitMap from './components/TransitMap'
import './index.css'

export default function App() {
  return (
    <div className="app">
      <Header />
      <main aria-label="Interactive map of Metro Vancouver">
        <TransitMap />
      </main>
      <footer className="project-credit px-4 py-2 sm:px-6">
        Beeline is an independent project unaffiliated with TransLink.
      </footer>
    </div>
  )
}
