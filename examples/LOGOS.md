# Logos: where the screenshot logos come from

The PNGs in `renders/` show 62 company logos, one SVG per ticker. Those files are **not in this repo**: `examples/logos/` is git-ignored (see [LEGAL.md](../LEGAL.md)). This page lists the source and license of each file, as a guide for filling the folder yourself.

The logos are trademarks of their owners. The kit is not affiliated with or endorsed by any of them.

## Fill the folder

1. Create `examples/logos/` and save each logo as `{TICKER}.svg` (for example `AAPL.svg`, `BRK.B.svg`).
2. For the Simple Icons rows: `npm pack simple-icons@16.40.0`, then copy `package/icons/<slug>.svg` to `{TICKER}.svg`. The screenshots add the brand color from `package/data/simple-icons.json` as `fill="#<hex>"` on the `<svg>` element.
3. For the Wikimedia Commons rows: download the original SVG from each file page.
4. Give each `<svg>` a `width` and `height` that match its `viewBox` (Chrome needs a size to scale the image). The screenshots also remove the light-gray background square from the Microsoft file.
5. Set `logoSource: ["./logos/{TICKER}.svg"]` in `config.js`. The page then loads the logos from your own server, with no calls to a logo service. To render the screenshots with them: `LOGOS="./logos/{TICKER}.svg" node render.mjs`.

## Sources and licenses

- [Simple Icons](https://simpleicons.org/) v16.40.0, CC0 1.0, for 26 companies.
- [Wikimedia Commons](https://commons.wikimedia.org/) for the 36 companies that Simple Icons does not have. Each file page marks the file as public domain (most as a logo too simple for copyright).

CC0 and public domain cover copyright only. They give no trademark rights, and trademark law still applies to how you use a logo. Check the file page and your use before you publish anything with them.

| Ticker | File | Source | License |
| --- | --- | --- | --- |
| AAPL | `AAPL.svg` | Simple Icons, `apple` (Apple), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| ABBV | `ABBV.svg` | Simple Icons, `abbvie` (Abbvie), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| ABT | `ABT.svg` | Simple Icons, `abbott` (Abbott), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| ADBE | `ADBE.svg` | Wikimedia Commons, [Adobe Corporate logo.svg](https://commons.wikimedia.org/wiki/File:Adobe_Corporate_logo.svg) | Public domain (per the file page) |
| AMD | `AMD.svg` | Simple Icons, `amd` (AMD), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| AMT | `AMT.svg` | Wikimedia Commons, [American Tower Corporation logo.svg](https://commons.wikimedia.org/wiki/File:American_Tower_Corporation_logo.svg) | Public domain (per the file page) |
| AMZN | `AMZN.svg` | Wikimedia Commons, [Amazon icon.svg](https://commons.wikimedia.org/wiki/File:Amazon_icon.svg) | Public domain (per the file page) |
| AVGO | `AVGO.svg` | Simple Icons, `broadcom` (Broadcom), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| BAC | `BAC.svg` | Simple Icons, `bankofamerica` (Bank of America), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| BKNG | `BKNG.svg` | Simple Icons, `bookingdotcom` (Booking.com), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| BRK.B | `BRK.B.svg` | Wikimedia Commons, [Berkshire Hathaway.svg](https://commons.wikimedia.org/wiki/File:Berkshire_Hathaway.svg) | Public domain (per the file page) |
| CAT | `CAT.svg` | Simple Icons, `caterpillar` (Caterpillar), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| COP | `COP.svg` | Wikimedia Commons, [ConocoPhillips Logo.svg](https://commons.wikimedia.org/wiki/File:ConocoPhillips_Logo.svg) | Public domain (per the file page) |
| COST | `COST.svg` | Wikimedia Commons, [Costco Wholesale logo 2010-10-26.svg](https://commons.wikimedia.org/wiki/File:Costco_Wholesale_logo_2010-10-26.svg) | Public domain (per the file page) |
| CRM | `CRM.svg` | Wikimedia Commons, [Salesforce.com logo.svg](https://commons.wikimedia.org/wiki/File:Salesforce.com_logo.svg) | Public domain (per the file page) |
| CSCO | `CSCO.svg` | Simple Icons, `cisco` (Cisco), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| CVX | `CVX.svg` | Wikimedia Commons, [Chevron Logo.svg](https://commons.wikimedia.org/wiki/File:Chevron_Logo.svg) | Public domain (per the file page) |
| DIS | `DIS.svg` | Wikimedia Commons, [Walt Disney wordmark.svg](https://commons.wikimedia.org/wiki/File:Walt_Disney_wordmark.svg) | Public domain (per the file page) |
| GE | `GE.svg` | Simple Icons, `generalelectric` (General Electric), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| GOOGL | `GOOGL.svg` | Simple Icons, `google` (Google), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| GS | `GS.svg` | Simple Icons, `goldmansachs` (Goldman Sachs), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| HD | `HD.svg` | Wikimedia Commons, [The Home Depot logo.svg](https://commons.wikimedia.org/wiki/File:The_Home_Depot_logo.svg) | Public domain (per the file page) |
| HON | `HON.svg` | Wikimedia Commons, [Honeywell logo.svg](https://commons.wikimedia.org/wiki/File:Honeywell_logo.svg) | Public domain (per the file page) |
| IBM | `IBM.svg` | Wikimedia Commons, [IBM logo.svg](https://commons.wikimedia.org/wiki/File:IBM_logo.svg) | Public domain (per the file page) |
| INTC | `INTC.svg` | Simple Icons, `intel` (Intel), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| ISRG | `ISRG.svg` | Wikimedia Commons, [Intuitive Surgical logo.svg](https://commons.wikimedia.org/wiki/File:Intuitive_Surgical_logo.svg) | Public domain (per the file page) |
| JNJ | `JNJ.svg` | Wikimedia Commons, [Johnson and Johnson Logo.svg](https://commons.wikimedia.org/wiki/File:Johnson_and_Johnson_Logo.svg) | Public domain (per the file page) |
| JPM | `JPM.svg` | Simple Icons, `chase` (Chase), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| KO | `KO.svg` | Simple Icons, `cocacola` (Coca-Cola), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| LIN | `LIN.svg` | Wikimedia Commons, [TheLindeGroup-Logo.svg](https://commons.wikimedia.org/wiki/File:TheLindeGroup-Logo.svg) | Public domain (per the file page) |
| LLY | `LLY.svg` | Wikimedia Commons, [Lilly-Logo.svg](https://commons.wikimedia.org/wiki/File:Lilly-Logo.svg) | Public domain (per the file page) |
| LOW | `LOW.svg` | Wikimedia Commons, [Lowes Companies Logo.svg](https://commons.wikimedia.org/wiki/File:Lowes_Companies_Logo.svg) | Public domain (per the file page) |
| MA | `MA.svg` | Simple Icons, `mastercard` (MasterCard), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| MCD | `MCD.svg` | Simple Icons, `mcdonalds` (McDonald's), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| META | `META.svg` | Simple Icons, `meta` (Meta), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| MRK | `MRK.svg` | Simple Icons, `merck` (Merck), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| MS | `MS.svg` | Wikimedia Commons, [Morgan Stanley Logo 1.svg](https://commons.wikimedia.org/wiki/File:Morgan_Stanley_Logo_1.svg) | Public domain (per the file page) |
| MSFT | `MSFT.svg` | Wikimedia Commons, [Microsoft logo.svg](https://commons.wikimedia.org/wiki/File:Microsoft_logo.svg) | Public domain (per the file page) |
| MU | `MU.svg` | Wikimedia Commons, [Micron Technology logo 2024.svg](https://commons.wikimedia.org/wiki/File:Micron_Technology_logo_2024.svg) | Public domain (per the file page) |
| NEE | `NEE.svg` | Wikimedia Commons, [NextEra Energy logo (1).svg](https://commons.wikimedia.org/wiki/File:NextEra_Energy_logo_(1).svg) | Public domain (per the file page) |
| NFLX | `NFLX.svg` | Simple Icons, `netflix` (Netflix), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| NVDA | `NVDA.svg` | Simple Icons, `nvidia` (NVIDIA), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| ORCL | `ORCL.svg` | Wikimedia Commons, [Oracle logo.svg](https://commons.wikimedia.org/wiki/File:Oracle_logo.svg) | Public domain (per the file page) |
| PEP | `PEP.svg` | Wikimedia Commons, [Pepsi 2023.svg](https://commons.wikimedia.org/wiki/File:Pepsi_2023.svg) | Public domain (per the file page) |
| PG | `PG.svg` | Wikimedia Commons, [Procter & Gamble logo.svg](https://commons.wikimedia.org/wiki/File:Procter_%26_Gamble_logo.svg) | Public domain (per the file page) |
| PLD | `PLD.svg` | Wikimedia Commons, [Prologis Logo Current.svg](https://commons.wikimedia.org/wiki/File:Prologis_Logo_Current.svg) | Public domain (per the file page) |
| PM | `PM.svg` | Wikimedia Commons, [Pmi logo text only.svg](https://commons.wikimedia.org/wiki/File:Pmi_logo_text_only.svg) | Public domain (per the file page) |
| QCOM | `QCOM.svg` | Simple Icons, `qualcomm` (Qualcomm), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| RTX | `RTX.svg` | Wikimedia Commons, [RTX Raytheon Technologies logo.svg](https://commons.wikimedia.org/wiki/File:RTX_Raytheon_Technologies_logo.svg) | Public domain (per the file page) |
| SHW | `SHW.svg` | Wikimedia Commons, [Sherwin Williams.svg](https://commons.wikimedia.org/wiki/File:Sherwin_Williams.svg) | Public domain (per the file page) |
| SO | `SO.svg` | Wikimedia Commons, [Southern Company logo new.svg](https://commons.wikimedia.org/wiki/File:Southern_Company_logo_new.svg) | Public domain (per the file page) |
| TMO | `TMO.svg` | Wikimedia Commons, [Thermo Fisher Scientific logo.svg](https://commons.wikimedia.org/wiki/File:Thermo_Fisher_Scientific_logo.svg) | Public domain (per the file page) |
| TMUS | `TMUS.svg` | Wikimedia Commons, [T-Mobile logo 2022.svg](https://commons.wikimedia.org/wiki/File:T-Mobile_logo_2022.svg) | Public domain (per the file page) |
| TSLA | `TSLA.svg` | Simple Icons, `tesla` (Tesla), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| TXN | `TXN.svg` | Wikimedia Commons, [Texas Instruments logo 2024.svg](https://commons.wikimedia.org/wiki/File:Texas_Instruments_logo_2024.svg) | Public domain (per the file page) |
| UBER | `UBER.svg` | Simple Icons, `uber` (Uber), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| UNH | `UNH.svg` | Wikimedia Commons, [UnitedHealth Group logo.svg](https://commons.wikimedia.org/wiki/File:UnitedHealth_Group_logo.svg) | Public domain (per the file page) |
| UNP | `UNP.svg` | Wikimedia Commons, [Union pacific railroad logo.svg](https://commons.wikimedia.org/wiki/File:Union_pacific_railroad_logo.svg) | Public domain (per the file page) |
| V | `V.svg` | Simple Icons, `visa` (Visa), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| WFC | `WFC.svg` | Simple Icons, `wellsfargo` (Wells Fargo), v16.40.0 | [CC0 1.0](https://github.com/simple-icons/simple-icons/blob/develop/LICENSE.md) |
| WMT | `WMT.svg` | Wikimedia Commons, [Walmart spark (2025).svg](https://commons.wikimedia.org/wiki/File:Walmart_spark_(2025).svg) | Public domain (per the file page) |
| XOM | `XOM.svg` | Wikimedia Commons, [ExxonMobil Logo.svg](https://commons.wikimedia.org/wiki/File:ExxonMobil_Logo.svg) | Public domain (per the file page) |
