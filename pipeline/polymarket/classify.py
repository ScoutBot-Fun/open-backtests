"""Rule-based market classification, checked against Polymarket's own fee labels.

Categories: game (one dated fixture), sports_other, crypto, weather, other.
Timing for games: end_date is the scheduled start for most team sports, but not for tennis, esports
or table tennis. It is trusted only when the market settled 45 minutes to 8 hours after it.
"""

GAME = r"^[a-z0-9]+-[a-z0-9]+-[a-z0-9]+-\d{4}-\d{2}-\d{2}"

# SQL expressions over a table with slug, event_slug, event_title, question.
CATEGORY = rf"""
case
  when regexp_matches(slug, '{GAME}') then 'game'
  when regexp_matches(slug, 'temperature|hurricane|rainfall|precipitation|snowfall|tornado|earthquake|hottest|celsius|fahrenheit') then 'weather'
  when regexp_matches(slug, '(^|-)(bitcoin|btc|ethereum|eth|solana|sol|xrp|dogecoin|doge|bnb|hyperliquid|hype|crypto|microstrategy|fdv|airdrop|zcash|cardano|litecoin|chainlink|stablecoin|usdt|usdc)(-|$)') then 'crypto'
  when regexp_matches(slug || ' ' || event_slug, '(^|[- ])(world-cup|fifa|fifwc|uefa|champions-league|europa|premier-league|la-?liga|serie-a|bundesliga|ligue-1|mls|nba|wnba|nfl|nhl|mlb|ufc|f1|formula-1|grand-prix|grand-slam|wimbledon|us-open|roland-garros|french-open|australian-open|atp|wta|tennis|golf|pga|masters|super-bowl|stanley-cup|world-series|tour-de-france|ballon-dor|golden-boot|heisman|cricket|ipl|ncaa|cfb|motogp|nascar|boxing|esports|valorant|counter-strike|cs2|dota|league-of-legends|championship|transfer|relegated)([- ]|$)') then 'sports_other'
  else 'other'
end"""

# All markets of one fixture share a group ("more-markets", "player-props" and so on are one game).
GROUP = rf"case when regexp_matches(slug, '{GAME}') then regexp_extract(slug, '{GAME}') else event_slug end"

FEE_RATE = {"game": 0.05, "sports_other": 0.05, "crypto": 0.07, "weather": 0.05, "other": 0.05}

START_KNOWN = "category = 'game' and settled_ts - epoch(end_date) between 45 * 60 and 8 * 3600"
