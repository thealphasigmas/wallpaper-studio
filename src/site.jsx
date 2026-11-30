import { email, pinterest, sitePath, studioWork } from './content.js'
import { JupiterStory } from './jupiter.jsx'
import performance from './pinterest-performance.json'

function Wordmark({ footer = false }) {
  return (
    <a className={`wordmark${footer ? ' wordmark-footer' : ''}`} href={sitePath('/')} aria-label="THE SIGMAS home">
      <img src={sitePath('/media/mark.png')} width="34" height="34" alt="" />
      <span>THE SIGMAS</span>
    </a>
  )
}

function Header({ path }) {
  const nav = [
    ['/what-we-do/', 'What we do'],
    ['/studio/', 'Studio'],
    ['/developer/', 'Developer'],
    ['/contact/', 'Contact'],
  ]
  return (
    <header className={path === '/' ? 'site-header site-header-home' : 'site-header'}>
      <div className="shell header-inner">
        <Wordmark />
        <nav aria-label="Main navigation">
          {nav.map(([href, label]) => (
            <a key={href} href={sitePath(href)} aria-current={path.startsWith(href) ? 'page' : undefined}>{label}</a>
          ))}
        </nav>
        <a className="pinterest-link" href={pinterest} target="_blank" rel="noreferrer">Pinterest</a>
      </div>
    </header>
  )
}

function Footer() {
  return (
    <footer className="site-footer">
      <div className="shell footer-inner">
        <Wordmark footer />
        <nav aria-label="Footer navigation">
          <a href={sitePath('/what-we-do/')}>What we do</a>
          <a href={sitePath('/studio/')}>Studio</a>
          <a href={sitePath('/developer/')}>Developer app</a>
          <a href={sitePath('/privacy/')}>Privacy policy</a>
          <a href={sitePath('/contact/')}>Contact</a>
          <a href={pinterest} target="_blank" rel="noreferrer">Pinterest</a>
        </nav>
        <span className="footer-credit">© {new Date().getUTCFullYear()} THE SIGMAS</span>
      </div>
    </footer>
  )
}

function WorkGraphic({ type }) {
  return (
    <div className="work-graphic">
      <img src={sitePath(`/media/horizon/study-${type}.webp`)} alt="" width="700" height="480" loading="lazy" />
    </div>
  )
}

function WorkCard({ work }) {
  return (
    <article className="work-card">
      <WorkGraphic type={work.type} />
      <div className="work-copy">
        <span className="eyebrow">{work.label}</span>
        <h3>{work.title}</h3>
        <p>{work.summary}</p>
      </div>
    </article>
  )
}

const metricLabels = {
  impressions: 'Impressions',
  pinClicks: 'Pin clicks',
  saves: 'Saves',
  outboundClicks: 'Outbound clicks',
}

function PinterestPerformance() {
  const shortNumber = new Intl.NumberFormat('en', { notation: 'compact', maximumFractionDigits: 2 })
  const fullNumber = new Intl.NumberFormat('en')
  const dateFormat = new Intl.DateTimeFormat('en-GB', { day: 'numeric', month: 'short', timeZone: 'UTC' })
  const from = new Date(performance.from)
  const through = new Date(performance.through)
  const period = dateFormat.formatRange(from, through)

  return (
    <section className="performance" aria-labelledby="performance-title">
      <div className="shell performance-inner">
        <div className="performance-heading">
          <h2 id="performance-title">Pinterest in numbers.</h2>
          <p>{period} {through.getUTCFullYear()} · Pinterest data via Metricool</p>
        </div>
        <dl className="performance-grid">
          {Object.entries(metricLabels).map(([key, label]) => (
            <div className="metric" key={key}>
              <dt>{label}</dt>
              <dd>
                <span aria-hidden="true" title={fullNumber.format(performance[key])}>{shortNumber.format(performance[key])}</span>
                <span className="sr-only">{fullNumber.format(performance[key])}</span>
              </dd>
            </div>
          ))}
        </dl>
        <a className="text-link" href={pinterest} target="_blank" rel="noreferrer">Find THE SIGMAS on Pinterest</a>
      </div>
    </section>
  )
}

function Home() {
  return (
    <>
      <JupiterStory />

      <section id="work" className="shell section" aria-labelledby="work-title">
        <div className="section-heading">
          <div>
            <span className="eyebrow"><span className="short-rule" aria-hidden="true" /> OUR WORK</span>
            <h2 id="work-title">From idea to screen.</h2>
          </div>
          <a className="text-link" href={sitePath('/what-we-do/')}>See how we work</a>
        </div>
        <div className="work-grid">
          {studioWork.map(work => <WorkCard work={work} key={work.id} />)}
        </div>
      </section>

      <PinterestPerformance />

      <section className="studio-band">
        <div className="shell studio-band-inner">
          <div>
            <span className="eyebrow"><span className="short-rule" aria-hidden="true" /> THE STUDIO</span>
            <h2>Space from an<br />Indian point of view.</h2>
          </div>
          <div>
            <p>Our work draws on spaceflight, imagined landscapes and Indian perspectives, with a visual direction tailored to each collection.</p>
            <a className="text-link" href={sitePath('/studio/')}>About THE SIGMAS</a>
          </div>
        </div>
      </section>
    </>
  )
}

function PageIntro({ label, title, children, artwork, actions }) {
  return (
    <header className={artwork ? 'page-intro page-intro-featured' : 'page-intro'}>
      <div className="page-intro-copy">
        <span className="eyebrow"><span className="short-rule" aria-hidden="true" />{label}</span>
        <h1>{title}</h1>
        {children && <p>{children}</p>}
        {actions}
      </div>
      {artwork && (
        <figure className="page-model">
          <img src={sitePath(`/media/page-models/${artwork.name}.webp`)} alt={artwork.alt} width="1080" height="730" />
        </figure>
      )}
    </header>
  )
}

function WhatWeDo() {
  return (
    <section className="shell section inner-page">
      <PageIntro label="OUR WORK" title="What we do" artwork={{ name: 'work', alt: 'Three offset screen plates with glass faces and copper edges' }}>
        THE SIGMAS develops visual concepts, designs wallpapers for desktop and mobile, and publishes themed collections on Pinterest.
      </PageIntro>
      <div className="process-list">
        {studioWork.map(work => (
          <section className="process-step" key={work.id} id={work.id}>
            <WorkGraphic type={work.type} />
            <div>
              <span className="eyebrow">{work.label}</span>
              <h2>{work.title}</h2>
              <p>{work.detail}</p>
            </div>
          </section>
        ))}
      </div>
    </section>
  )
}

function Studio() {
  return (
    <section className="shell section inner-page">
      <PageIntro label="ABOUT THE STUDIO" title="THE SIGMAS" artwork={{ name: 'studio', alt: 'A sculpted graphite ribbon twisting along a polished copper edge' }}>
        An independent digital wallpaper studio with a view toward space.
      </PageIntro>
      <div className="studio-details prose">
        <h2>From orbit to desktop.</h2>
        <p>THE SIGMAS explores planetary landscapes, imagined expeditions and Indian spaceflight through digital art. We build distinct visual directions for wallpaper collections and adapt the artwork to the way people use their devices.</p>
        <p>The opening scene uses a Cassini cloud map to bring Jupiter’s bands and faint dust rings to life as you scroll.</p>
        <div className="button-row">
          <a className="button button-dark" href={sitePath('/what-we-do/')}>See our process</a>
          <a className="button button-outline" href={pinterest} target="_blank" rel="noreferrer">Find us on Pinterest</a>
        </div>
      </div>
    </section>
  )
}

function Developer() {
  return (
    <section className="shell section inner-page">
      <PageIntro label="PINTEREST DEVELOPER APPLICATION" title="THE SIGMAS Studio" artwork={{ name: 'developer', alt: 'Two machined modules linked by curved copper conduits' }}>
        An internal app for publishing THE SIGMAS wallpapers to its Pinterest business account and reviewing how those Pins perform.
      </PageIntro>
      <div className="editorial-grid">
        <aside className="editorial-aside">
          <span className="eyebrow">INTEGRATION STATUS</span>
          <h2>Planned integration</h2>
          <p>Pinterest API access has yet to be granted. This page describes the proposed app and its intended use.</p>
          <a className="text-link" href={sitePath('/privacy/')}>Privacy policy</a>
        </aside>
        <div className="prose">
          <section>
            <h2>Who uses the app</h2>
            <p>The studio operator would connect its own Pinterest business account using Pinterest OAuth. The proposed tool is for the studio’s own boards, Pins and publishing workflow.</p>
          </section>
          <section>
            <h2>How it would use the Pinterest API</h2>
            <dl className="scope-list">
              <div><dt>Choose a board</dt><dd>Read the studio’s boards so the operator can select where a wallpaper should appear.</dd></div>
              <div><dt>Publish approved artwork</dt><dd>Create a Pin with a studio-selected wallpaper, title, description and destination link after the operator chooses its board and publishing time.</dd></div>
              <div><dt>Review Pin performance</dt><dd>Read the studio’s own Pins and available aggregate metrics, such as impressions, saves and outbound clicks, to compare wallpaper collections.</dd></div>
            </dl>
          </section>
          <section>
            <h2>Authorization and data</h2>
            <p>The connection would use permissions limited to this workflow. Any scheduled publishing would run inside the studio app. The <a href={sitePath('/privacy/')}>privacy policy</a> describes data handling and how to reach THE SIGMAS.</p>
          </section>
        </div>
      </div>
    </section>
  )
}

function Privacy() {
  return (
    <section className="shell section inner-page">
      <PageIntro label="THE SIGMAS" title="Privacy policy" artwork={{ name: 'privacy', alt: 'A layered graphite shield with a closed copper lock' }}>
        This policy covers the THE SIGMAS studio website and describes the proposed Pinterest integration for THE SIGMAS Studio.
      </PageIntro>
      <div className="editorial-grid">
        <aside className="editorial-aside">
          <span className="eyebrow">CONTACT</span>
          <h2>THE SIGMAS</h2>
          <p>For a privacy question or a deletion request, email the studio at the address below.</p>
          <a className="text-link" href={`mailto:${email}`}>{email}</a>
        </aside>
        <div className="prose">
          <section>
            <h2>Public website</h2>
            <p>You can read about the studio without an account. The site itself has no sign-in, forms, advertising trackers or analytics tags. The hosting provider may process standard request data, such as IP addresses and browser information, for website delivery, security and operations.</p>
          </section>
          <section>
            <h2>Links to Pinterest</h2>
            <p>When you follow a Pinterest link, Pinterest handles your visit under its <a href="https://policy.pinterest.com/en/privacy-policy" target="_blank" rel="noreferrer">privacy policy</a>. The studio website has no Pinterest login or embedded Pinterest widgets.</p>
          </section>
          <section>
            <h2>Proposed app and Pinterest data</h2>
            <p>The proposed studio app would use Pinterest OAuth to connect the studio’s own Pinterest business account. Its intended data includes account and board identifiers, Pin content and identifiers, authorized access tokens, and aggregate Pin performance metrics for publishing and internal reporting. The integration is still planned, and the studio website currently collects no Pinterest API data.</p>
          </section>
          <section>
            <h2>Access and deletion</h2>
            <p>If the integration is enabled, the connected account owner would be able to revoke the app’s Pinterest permissions in Pinterest account settings. The owner may contact THE SIGMAS to request removal of stored integration data. Items already published on Pinterest are managed on Pinterest.</p>
          </section>
        </div>
      </div>
    </section>
  )
}

function Contact() {
  return (
    <section className="shell section inner-page">
      <PageIntro
        label="CONTACT THE STUDIO"
        title="Get in touch."
        artwork={{ name: 'contact', alt: 'A copper letter emerging from a folded graphite envelope' }}
        actions={(
          <div className="contact-address">
            <span className="eyebrow">STUDIO EMAIL</span>
            <a className="text-link" href={`mailto:${email}`}>{email}</a>
          </div>
        )}
      >
        Email us about creative collaborations, wallpaper licensing, Pinterest integration or privacy.
      </PageIntro>
    </section>
  )
}

export function App({ path }) {
  const views = {
    '/': <Home />,
    '/what-we-do/': <WhatWeDo />,
    '/studio/': <Studio />,
    '/developer/': <Developer />,
    '/privacy/': <Privacy />,
    '/contact/': <Contact />,
  }
  const page = views[path] ?? (
    <section className="shell section inner-page">
      <PageIntro label="PAGE NOT FOUND" title="Off the map." />
      <a className="button button-dark" href={sitePath('/')}>Back to THE SIGMAS</a>
    </section>
  )

  return (
    <>
      <a href="#main" className="skip-link">Skip to content</a>
      <Header path={path} />
      <main id="main">{page}</main>
      <Footer />
    </>
  )
}
