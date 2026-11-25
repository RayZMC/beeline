export default function Header() {
  return (
    <header className="masthead flex flex-wrap items-center justify-between gap-x-4 gap-y-2 px-4 py-3 sm:px-6">
      <div className="flex flex-col gap-x-5 gap-y-1 sm:flex-row sm:items-center">
        <h1 className="wordmark">beeline<span>.</span></h1>
        <p className="tagline m-0">See your city in motion.</p>
      </div>
      <p className="region m-0 text-sm font-semibold">Metro Vancouver</p>
    </header>
  )
}
