# Sources checked again on 2026-12-12 (second corrections)

Read with both reviews in mind. Each line: what the source says, in our words, and what follows for the model.

## Balancing interval: hourly

- Tauron, "Mikrobilansowanie - zasady rozliczania": since 2022-04-01 the seller balances energy per hour, summing
  import and export over all phases in each hour.
  https://www.tauron.pl/dla-domu/obsluga-i-pomoc/strefa-prosumenta/mikrobilansowanie-zasady-rozliczania
- Enea, net-billing annex for prosumers (edition of 2025-02-03): Eb(t) is the energy summarily balanced in hour t; the
  operator supplies hourly quantities before and after balancing.
  https://www.enea.pl/sites/default/files/2025-04/Za%C5%82%C4%85cznik_Pros_UK_NB_4_EDIT_03_02_2025.pdf
- PGE Energetyka Kolejowa, annex 13 (net billing): the same Eb(t) per hour; the export value of a month sums the
  negative Eb(t) of its settlement periods.
  https://pgeenergetykakolejowa.pl/files/pdf/Zalacznik-nr-13-Zasady-rozliczenia-net-billing-uniwersalny.pdf
- PGE, prosumer guide Q&A: the balanced quantity is computed for each hour separately; the prices used are PSE's
  15-minute RCE. https://www.gkpge.pl/dla-domu/strefa-klienta/przewodnik-prosumenta/pytania-i-odpowiedzi
- Globenergia, ministry's answer (2025): the energy fed in during an hour is divided by four and multiplied by the
  prices of the four quarter-hours.
  https://globenergia.pl/ceny-kwadransowe-dla-prosumentow-juz-w-czerwcu-ministerstwo-odpowiada/
- Globenergia (2024) and PV Index: balancing stays hourly although prices change every 15 minutes.
  https://globenergia.pl/rozliczanie-rce-jest-godzinowe-czy-kwadransowe-rozwiewamy-watpliwosci/
  https://pvindex.pl/edukacja/bilansowanie-godzinowe-energii-fotowoltaicznej

Model: hourly balancing; net hourly export x mean of the hour's max(RCE, 0). Was: per quarter-hour.

## Deposit timing

- Energa, net-billing page: a month's deposit is set, raised by 1.23 and assigned to the account in the next month.
  https://www.energa.pl/dom/strefa-prosumenta/net-billing
- PGE Energetyka Kolejowa, annex 13: the same; unused funds after 12 months are refunded by the end of the 13th month
  after the month in question.
- Tax interpretation 0114-KDIP4-1.4012.121.2025.2.MK (2025-06-04), quoting the RES act: assigned in the next month,
  usable for 12 months from assignment.
- Akademia Fotowoltaiki: a month's deposit cannot pay for that month's energy.
  https://akademia-fotowoltaiki.pl/net-billing-zasady-rozliczania/

Model: usable from the next month for 12 months; refund at the end of month 13. Was: from the export month.

## Checked and unchanged

- Refund cap: 30 % (RCE option) of the export value before the 1.23 factor. Energydock (2026).
  https://energydock.pl/depozyt-prosumencki-jak-powstaje-i-kiedy-przepada/ ; Senate analysis of 2024-11-19.
- Negative RCE counts as zero for an ordinary prosumer (art. 4b ust. 2 pkt 2 of the RES act). Globenergia,
  Gramwzielone.
- The deposit pays for energy only, not distribution or fixed fees.
- PME2 (call from 2026-10-20): battery at least 10 kWh and at least 2 kWh per kWp; 30 % of eligible cost, at most
  800 PLN/kWh and 16,000 PLN for net billing; bonus of up to 2,000 PLN for EU-made equipment (not modelled).
  https://samorzad.gov.pl/web/gmina-branszczyk/nawet-19-tys-zl-dofinansowania-na-przydomowy-magazyn-energii-rusza-nowy-program-nfosigw
- Dynamic offers: prices per quarter-hour since October 2025. Whether negative prices are passed through depends on
  the offer (stays as modelled: passed through).
- Marginal ageing cost: He et al., "Power system dispatch with marginal degradation cost of battery storage"
  (arXiv 1904.07771), and Kumtepeli et al., "Depreciation cost is a poor proxy for revenue lost to aging in grid
  storage optimization" (arXiv 2403.10617), both support pricing ageing at the margin rather than at the
  average depreciation; the planners' marginal wear (elasticity x average) is in that spirit.

## Capacity charge (added 08:45): tiers follow grid import

- URE rates for households, 2026, unchanged for 2027 (net PLN/month): 4.29 below 500 kWh a year, 10.31 for 500 to
  1,200, 17.18 above 1,200 to 2,800, 24.05 above 2,800. Gramwzielone, "Rachunki za energię w 2027 r. URE podał
  wysokość opłaty mocowej". https://www.gramwzielone.pl/?p=20383977
- The tier follows the energy taken from the grid, not what PV supplies on site (consumer guides: instalgram.pl,
  pvguru.pl, energio.pl). https://instalgram.pl/blog/oplata-mocowa-a-fotowoltaika

Model: 12 x the tier's gross rate, tier set by the scored year's hourly-balanced import. Was: left out as fixed.

## Noted, not modelled

- Enea waives its monthly seller fee on the "Ceny Dynamiczne" offer for customers with a home battery (2026); the fee
  is 9.99 to 22.29 PLN gross a month on "Ceny Dynamiczne MAX" (price list). That is up to about 120-270 PLN a year
  for a battery owner on that one offer; fixed seller fees are left out of every tariff here.
  https://globenergia.pl/enea-usuwa-jedna-oplate-z-rachunku-za-prad-ale-tylko-dla-posiadaczy-magazynow-energii/
  https://www.enea.pl/media/9295/cennik-oferty-ceny-dynamiczne-max.pdf
