import TransitMap from './components/TransitMap'
import './index.css'

export default function App() {
  return (
    <div className="app">
      <header>
        <h1>beeline.</h1>
        <p>See your city in motion.</p>
      </header>
      <main aria-label="Interactive map of Metro Vancouver">
        <TransitMap />
      </main>
    </div>
  )
}
