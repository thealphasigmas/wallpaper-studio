const base = import.meta.env.BASE_URL

export const origin = import.meta.env.VITE_SITE_ORIGIN ?? 'https://the-sigmas-studio.lord-8992.chatgpt.site'

export function sitePath(path) {
  return base + path.slice(1)
}
export const pinterest = 'https://www.pinterest.com/alpha7555/'
export const email = 'slip-spew-fox@duck.com'

export const studioWork = [
  {
    id: 'direction',
    label: 'RESEARCH & ART DIRECTION',
    title: 'Develop a visual concept.',
    summary: 'We research visual trends and references, then build a direction around the subject, palette and mood.',
    detail: 'We start with a subject worth exploring, gather references and decide how it should feel on a screen. A collection gets its own palette, lighting direction and compositional rules so the artworks belong together.',
    type: 'direction',
  },
  {
    id: 'wallpaper-design',
    label: 'DESKTOP & MOBILE DESIGN',
    title: 'Compose for the screen.',
    summary: 'We create and refine wallpapers for widescreen desktops and vertical phone displays.',
    detail: 'We consider the device from the first composition. On phones we leave space for the clock and interface. On desktops we plan how the frame works around icons and window layouts. We refine color, crops and distracting visual details before preparing each format.',
    type: 'format',
  },
  {
    id: 'pinterest',
    label: 'PUBLISHING & ANALYTICS',
    title: 'Share and measure.',
    summary: 'We publish themed collections on Pinterest and use Pin performance to guide future work.',
    detail: 'We group artwork into relevant boards and track which Pins earn impressions, saves and outbound clicks. Those signals help us choose which subjects, compositions and presentations to explore next.',
    type: 'publish',
  },
]

export const pages = {
  '/': {
    title: 'THE SIGMAS — Independent Wallpaper Studio',
    description: 'THE SIGMAS develops visual concepts, designs wallpapers for desktop and mobile, and publishes themed collections on Pinterest.',
  },
  '/what-we-do/': {
    title: 'What We Do — THE SIGMAS',
    description: 'Explore the THE SIGMAS creative workflow, from visual research and wallpaper design to Pinterest publishing and analytics.',
  },
  '/studio/': {
    title: 'About the Studio — THE SIGMAS',
    description: 'Meet THE SIGMAS, an independent digital wallpaper studio exploring space, landscape and visual storytelling.',
  },
  '/developer/': {
    title: 'Pinterest Developer App — THE SIGMAS',
    description: 'Purpose, intended Pinterest API permissions and data handling for the THE SIGMAS Studio app.',
  },
  '/contact/': {
    title: 'Contact — THE SIGMAS',
    description: 'Contact THE SIGMAS about collaborations, wallpaper licensing or its Pinterest developer application.',
  },
  '/privacy/': {
    title: 'Privacy Policy — THE SIGMAS',
    description: 'Privacy information for the THE SIGMAS website and its planned Pinterest Studio integration.',
  },
}

export function getPath(pathname) {
  const relativePath = pathname.startsWith(base) ? pathname.slice(base.length - 1) : pathname
  return relativePath.endsWith('/') ? relativePath : `${relativePath}/`
}
