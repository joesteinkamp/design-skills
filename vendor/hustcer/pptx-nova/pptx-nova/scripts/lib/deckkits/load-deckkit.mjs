import * as amberLedger from '../../../assets/deckkits/amber-ledger/amber-ledger.kit.mjs'
import * as biennaleYellow from '../../../assets/deckkits/biennale-yellow/biennale-yellow.kit.mjs'
import * as blackGold from '../../../assets/deckkits/black-gold/black-gold.kit.mjs'
import * as blueResearch from '../../../assets/deckkits/blue-research/blue-research.kit.mjs'
import * as broadside from '../../../assets/deckkits/broadside/broadside.kit.mjs'
import * as cartesian from '../../../assets/deckkits/cartesian/cartesian.kit.mjs'
import * as clearImpact from '../../../assets/deckkits/clear-impact/clear-impact.kit.mjs'
import * as clearValue from '../../../assets/deckkits/clear-value/clear-value.kit.mjs'
import * as consultingDark from '../../../assets/deckkits/consulting-dark/consulting-dark.kit.mjs'
import * as editorialForest from '../../../assets/deckkits/editorial-forest/editorial-forest.kit.mjs'
import * as greenSlate from '../../../assets/deckkits/green-slate/green-slate.kit.mjs'
import * as longTable from '../../../assets/deckkits/long-table/long-table.kit.mjs'
import * as mckinseyBlue from '../../../assets/deckkits/mckinsey-blue/mckinsey-blue.kit.mjs'
import * as midnightPulse from '../../../assets/deckkits/midnight-pulse/midnight-pulse.kit.mjs'
import * as monochrome from '../../../assets/deckkits/monochrome/monochrome.kit.mjs'
import * as paperScholar from '../../../assets/deckkits/paper-scholar/paper-scholar.kit.mjs'
import * as pinkScript from '../../../assets/deckkits/pink-script/pink-script.kit.mjs'
import * as skyCompass from '../../../assets/deckkits/sky-compass/sky-compass.kit.mjs'
import * as swissGrid from '../../../assets/deckkits/swiss-grid/swiss-grid.kit.mjs'
import * as tealJournal from '../../../assets/deckkits/teal-journal/teal-journal.kit.mjs'
import * as violetMomentum from '../../../assets/deckkits/violet-momentum/violet-momentum.kit.mjs'
import * as warmClay from '../../../assets/deckkits/warm-clay/warm-clay.kit.mjs'
import { deckkitModulePath } from './module-path.mjs'

// Static registry of bundled DeckKit modules so runtime code never performs
// dynamic module loading with computed paths. Keep aligned with assets/deckkits/catalog.json.
const BUNDLED_DECKKIT_MODULES = new Map([
  ['amber-ledger', amberLedger],
  ['biennale-yellow', biennaleYellow],
  ['black-gold', blackGold],
  ['blue-research', blueResearch],
  ['broadside', broadside],
  ['cartesian', cartesian],
  ['clear-impact', clearImpact],
  ['clear-value', clearValue],
  ['consulting-dark', consultingDark],
  ['editorial-forest', editorialForest],
  ['green-slate', greenSlate],
  ['long-table', longTable],
  ['mckinsey-blue', mckinseyBlue],
  ['midnight-pulse', midnightPulse],
  ['monochrome', monochrome],
  ['paper-scholar', paperScholar],
  ['pink-script', pinkScript],
  ['sky-compass', skyCompass],
  ['swiss-grid', swissGrid],
  ['teal-journal', tealJournal],
  ['violet-momentum', violetMomentum],
  ['warm-clay', warmClay],
])

export function bundledDeckkitIds() {
  return [...BUNDLED_DECKKIT_MODULES.keys()].sort()
}

export function loadDeckkitModule(entry) {
  deckkitModulePath(entry)
  const mod = BUNDLED_DECKKIT_MODULES.get(entry.id)
  if (!mod) {
    throw new Error(
      `DeckKit "${entry.id}" is not registered in the static DeckKit loader (scripts/lib/deckkits/load-deckkit.mjs)`,
    )
  }
  return mod
}
