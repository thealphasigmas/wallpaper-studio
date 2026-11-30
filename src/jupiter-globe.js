const TAU = Math.PI * 2
const baseMeridian = 0.404
const rotationTurns = 1.02
const roll = 0.18
const cameraLatitude = 0.095
const flattening = 0.936
const bound = (x, min, max) => Math.max(min, Math.min(max, x))

// Project each visible point of the oblate globe once. Only longitude changes
// as the clouds rotate, so frames need no per-pixel trigonometry.
export function createJupiterGlobe(size, width, height, texture, output) {
  const radius = size * 0.477
  const half = size / 2
  const count = size * size
  const columns = new Float32Array(count)
  const rows = new Int32Array(count)
  const light = new Float32Array(count)
  const offsets = new Uint32Array(count)
  const limb = new Uint8Array(count)
  const cosRoll = Math.cos(roll)
  const sinRoll = Math.sin(roll)
  const cosLatitude = Math.cos(cameraLatitude)
  const sinLatitude = Math.sin(cameraLatitude)
  let visible = 0

  for (let y = 0; y < size; y++) {
    const screenY = (half - y - .5) / radius
    for (let x = 0; x < size; x++) {
      const screenX = (x + .5 - half) / radius
      const east = screenX * cosRoll + screenY * sinRoll
      const north = (-screenX * sinRoll + screenY * cosRoll) / flattening
      const distance = Math.sqrt(east * east + north * north)
      const index = (y * size + x) * 4

      if (distance > 1) {
        if (distance < 1.039) {
          const sunlight = bound(-east * .58 + north * .39 + .2, 0, 1)
          const haze = 21 * Math.exp(-(distance - 1) * 115) * sunlight
          output[index] = 216
          output[index + 1] = 185
          output[index + 2] = 166
          output[index + 3] = haze
        }
        continue
      }

      const front = Math.sqrt(1 - distance * distance)
      const latitude = Math.asin(bound(north * cosLatitude + front * sinLatitude, -1, 1))
      const face = front * cosLatitude - north * sinLatitude
      const longitude = Math.atan2(east, face) / TAU
      const solar = -screenX * .55 + screenY * .39 + front * .738
      const daylight = bound((solar + .069) / 1.02, 0, 1)
      const directional = .065 + Math.pow(daylight, .71) * 1.14
      const haze = Math.pow(distance, 14) * bound(solar + .16, 0, 1)

      offsets[visible] = index
      rows[visible] = Math.min(height - 1, Math.round((.5 - latitude / Math.PI) * (height - 1))) * width * 4
      columns[visible] = (longitude + baseMeridian + 1) * width
      light[visible] = directional
      limb[visible] = haze * 52
      output[index + 3] = bound((1 - distance) * radius + .46, 0, 1) * 255
      visible++
    }
  }

  return {
    draw(turn) {
      const delta = (turn % 1) * width
      for (let i = 0; i < visible; i++) {
        const column = columns[i] + delta
        const whole = Math.floor(column)
        const subpixel = column - whole
        const repeat = whole % width
        const a = rows[i] + repeat * 4
        const b = repeat === width - 1 ? rows[i] : a + 4
        const target = offsets[i]
        const sun = light[i]
        const haze = limb[i]
        output[target] = (texture[a] + (texture[b] - texture[a]) * subpixel) * sun * 1.047 + haze
        output[target + 1] = (texture[a + 1] + (texture[b + 1] - texture[a + 1]) * subpixel) * sun + haze * .74
        output[target + 2] = (texture[a + 2] + (texture[b + 2] - texture[a + 2]) * subpixel) * sun * .942 + haze * .57
      }
    },
  }
}

export function progressToTurn(progress) {
  return progress * rotationTurns
}
