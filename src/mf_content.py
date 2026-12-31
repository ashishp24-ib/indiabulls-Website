"""The written content of each mutual fund category page built by mf_generic.py. One P(...) per page; facts follow SEBI's scheme categories.
cats: words that pick the schemes out of AMFI's category names; name: a pattern the scheme name must also match; label: the name in the side list."""

PAGES = []
E_, D_, H_, O_ = 'equity-funds', 'debt-funds', 'hybrid-funds', ''


def P(slug, parent, h1, label, cats, tax, lead, what, how, who, choose, risks, faq, name=None, notname=None, notice=None):
    PAGES.append(dict(slug=slug, parent=parent, h1=h1, label=label, cats=cats, tax=tax, lead=lead, what=what, how=how, who=who, choose=choose, risks=risks, faq=faq,
                      name=name, notname=notname, notice=notice, path='/mutual-funds/' + (parent + '/' if parent else '') + slug))


# ------------------------------------------------------------------ equity
P('flexi-cap-funds', E_, 'Flexi Cap Funds', 'Flexi Cap', ['Flexi Cap'], 'equity',
  'Equity funds that can buy large, mid and small companies in any mix.',
  'A flexi cap fund keeps at least 65% in shares and is free to choose company sizes. The manager can lean on large companies in a nervous market and add smaller ones when they look attractive.',
  'Because there is no fixed split, two flexi cap funds can behave very differently. One may hold mostly large companies, another a third in mid and small caps. The factsheet shows the current mix.',
  [('One core equity fund', 'You want a single fund that covers the whole market.'), ('Goals 5 years or more', 'Your money can ride out a falling market.'), ('Trust in a manager', 'You are happy to leave the size mix to the fund.')],
  [('Current size mix', 'See how much sits in large, mid and small companies.'), ('Record across market falls', 'Compare how far it fell, not only how much it gained.'), ('Overseas holdings', 'Some schemes own foreign shares, which adds currency risk.')],
  [('Manager’s call', 'the size mix may be wrong for the market that follows.'), ('Style risk', 'a fund’s way of picking shares can lag for years.')],
  [('What is the difference between flexi cap and multi cap funds?', 'A multi cap fund must keep at least 25% each in large, mid and small companies. A flexi cap fund has no such split.'),
   ('Is a flexi cap fund good for long-term SIP?', 'It can suit a goal five years or more away, because it can move between company sizes. Returns are not assured.')])
P('small-cap-funds', E_, 'Small Cap Mutual Funds', 'Small Cap', ['Small Cap'], 'equity',
  'Equity funds that put most of their money in companies ranked 251 and below by size.',
  'A small cap fund keeps at least 65% in small companies, those outside the 250 largest listed ones. These firms can grow quickly from a low base, and can also struggle badly.',
  'Small company shares trade less, so prices move sharply when many investors buy or sell at once. Some funds limit large one-time investments when they find too few good shares to buy.',
  [('Long horizon', 'Seven years or more is a sensible minimum.'), ('A strong stomach', 'A fall of a third or more in a bad year should not make you sell.'), ('A satellite holding', 'It sits beside a large cap or index fund rather than replacing it.')],
  [('Fund size', 'A very large small cap fund can find it hard to buy and sell.'), ('Liquidity', 'Check how many days the fund says it needs to sell its holdings.'), ('Spread of holdings', 'More names means less damage from any one company.')],
  [('Sharp falls', 'small caps often fall much more than the Nifty 50.'), ('Liquidity risk', 'selling in a weak market can be slow and costly.')],
  [('Are small cap funds safe?', 'They are among the riskiest equity funds. They suit money you will not need for many years.'),
   ('Is SIP or lump sum better in small cap funds?', 'A SIP spreads purchases across prices, which many investors prefer for a category that swings this much.')])
P('mid-cap-funds', E_, 'Mid Cap Mutual Funds', 'Mid Cap', ['Mid Cap'], 'equity',
  'Equity funds investing mainly in companies ranked 101 to 250 by size.',
  'A mid cap fund keeps at least 65% in medium sized companies. These businesses are past the start-up stage but still have room to grow into market leaders.',
  'Mid caps usually move more than large companies and less than small ones. The rest of the portfolio, up to 35%, can go into large or small companies, which changes the risk.',
  [('Growth with some caution', 'You want more than large caps without going all the way to small.'), ('Goals 5 to 7 years away', 'Time to recover from a weak patch.'), ('Existing large cap holders', 'A second layer beside a large cap or index fund.')],
  [('What is in the other 35%', 'Large caps soften falls; small caps add to them.'), ('Consistency', 'Look at several 3 year periods, not one.'), ('Fund size', 'Very large funds have less room in mid sized shares.')],
  [('Higher swings', 'mid caps can fall well below large caps in a bad market.'), ('Valuation risk', 'popular mid caps can become expensive and then drop.')],
  [('Mid cap or small cap: which is better?', 'Neither is better for everyone. Mid caps have usually swung less than small caps.'),
   ('How long should I stay in a mid cap fund?', 'Plan for at least five to seven years.')])
P('large-cap-funds', E_, 'Large Cap Mutual Funds', 'Large Cap', ['Large Cap Fund'], 'equity',
  'Equity funds holding mainly the 100 largest listed companies.',
  'A large cap fund keeps at least 80% in the 100 largest companies by market value. These are established businesses, widely tracked and easy to trade.',
  'Because the universe is small and well studied, many large cap funds hold similar shares. Cost and consistency therefore matter more than in other equity categories.',
  [('First equity fund', 'A steadier way to start with shares.'), ('Goals 5 years or more', 'Equity still falls, so keep time on your side.'), ('Core of a portfolio', 'The base around which riskier funds sit.')],
  [('Against an index fund', 'Check whether it has beaten a Nifty 100 fund after costs.'), ('Expense ratio', 'A high fee is hard to earn back among large companies.'), ('Top holdings', 'See how much sits in the ten largest positions.')],
  [('Market risk', 'large companies also fall in a broad sell-off.'), ('Index-like returns', 'some funds charge active fees for results close to the index.')],
  [('Large cap fund or Nifty 50 index fund?', 'An index fund costs less and tracks the market. A large cap fund tries to do better and may not.'),
   ('Are large cap funds low risk?', 'They are lower risk than mid and small cap funds, but still equity funds that can fall sharply.')])
P('large-and-midcap-funds', E_, 'Large & Mid Cap Funds', 'Large & Mid Cap', ['Large & Mid Cap'], 'equity',
  'Equity funds with at least 35% each in large and mid sized companies.',
  'A large and mid cap fund must hold both: at least 35% in the 100 largest companies and at least 35% in the next 150.',
  'The rule keeps a steady share in mid caps, so the fund swings more than a large cap fund. The remaining 30% is at the manager’s choice.',
  [('Balance of size', 'You want stability and growth in one fund.'), ('Goals 5 years or more', 'Mid cap weight needs time.'), ('Fewer funds', 'One scheme in place of separate large and mid cap funds.')],
  [('Use of the free 30%', 'It tells you how cautious or bold the manager is.'), ('Overlap', 'Compare holdings with other funds you own.'), ('Expense ratio', 'Lower cost leaves more of the return with you.')],
  [('Mid cap weight', 'at least 35% mid caps adds to falls.'), ('Overlap risk', 'holding it with large and mid cap funds may repeat the same shares.')],
  [('How is it different from a flexi cap fund?', 'A large and mid cap fund has fixed minimums of 35% each. A flexi cap fund has none.'),
   ('Is it suitable for beginners?', 'It can be, if you accept higher swings than a large cap fund.')])
P('multi-cap-funds', E_, 'Multi Cap Funds', 'Multi Cap', ['Multi Cap'], 'equity',
  'Equity funds that always hold large, mid and small companies together.',
  'A multi cap fund keeps at least 25% each in large, mid and small companies, so at least 75% is in shares across all three.',
  'With half or more in mid and small caps by design, a multi cap fund usually swings more than a flexi cap fund that leans on large companies.',
  [('Whole market exposure', 'One fund with a guaranteed share of each size.'), ('Goals 7 years or more', 'The small and mid cap weight needs patience.'), ('Disciplined split', 'You do not want the manager to drop a segment.')],
  [('Mid and small cap share', 'Anything above the minimum raises risk.'), ('Number of holdings', 'A wide spread is common and helps.'), ('Falls in past corrections', 'Compare with other multi cap funds.')],
  [('Built-in small cap risk', 'at least a quarter is always in small companies.'), ('No escape route', 'the manager cannot move fully to large caps.')],
  [('Multi cap or flexi cap?', 'Multi cap fixes a minimum in each size. Flexi cap leaves it to the manager and is often steadier.'),
   ('Do multi cap funds have a lock-in?', 'No, open-ended multi cap funds can be redeemed on any business day.')])
P('elss-funds', E_, 'ELSS Mutual Funds', 'ELSS', ['ELSS'], 'equity',
  'Tax saving equity funds with a three year lock-in.',
  'An Equity Linked Savings Scheme invests at least 80% in shares. Money put in qualifies for the section 80C deduction of up to ₹1.5 lakh a year, under the old tax regime only.',
  'Each investment is locked for three years. In a SIP, every instalment has its own three year lock-in. The new tax regime gives no 80C deduction.',
  [('Old regime taxpayers', 'You still have room under section 80C.'), ('Equity for 3 years or more', 'The lock-in is a minimum, not a target.'), ('Monthly tax planners', 'A SIP spreads the saving across the year.')],
  [('Check your tax regime first', 'Without 80C the lock-in buys no tax benefit.'), ('5 year record', 'It matches the way the money is held better than 1 year.'), ('Expense ratio', 'You will pay it for at least three years.')],
  [('No early exit', 'you cannot redeem for three years, even in a fall.'), ('Equity risk', 'the value can be below what you invested when the lock-in ends.')],
  [('Is ELSS still useful under the new tax regime?', 'Not for the deduction, which the new regime does not give. It is then like any equity fund with a lock-in.'),
   ('Can I withdraw ELSS before 3 years?', 'No. Units can be redeemed only after three years from the date of each investment.')])
P('focused-funds', E_, 'Focused Funds', 'Focused', ['Focused'], 'equity',
  'Equity funds with a tight portfolio of no more than 30 shares.',
  'A focused fund can own at most 30 companies. Each holding carries more weight, so good and bad picks both show clearly in returns.',
  'The fund states whether it looks at large, mid or small companies, or all of them. That choice affects risk as much as the small number of holdings.',
  [('Conviction investors', 'You want a manager’s best ideas.'), ('Goals 5 years or more', 'Concentrated picks can take time.'), ('Diversified elsewhere', 'You already hold broad funds.')],
  [('Company size mix', 'Large cap leaning funds tend to swing less.'), ('Top ten weight', 'A very high figure means heavy concentration.'), ('Manager tenure', 'Results depend strongly on who picks.')],
  [('Concentration', 'one poor holding can hurt the whole fund.'), ('Manager risk', 'a change of manager can change the portfolio.')],
  [('How many stocks does a focused fund hold?', 'No more than 30.'), ('Are focused funds riskier than flexi cap funds?', 'Often, because fewer shares carry the money.')])
P('value-funds', E_, 'Value Funds', 'Value Oriented', ['Value Fund'], 'equity',
  'Equity funds that look for shares priced below what the business is worth.',
  'A value fund buys companies that look cheap against their earnings, assets or cash flow, and waits for the market to notice.',
  'Value investing can trail for long stretches while fast growing shares lead, then recover quickly. Patience is the main requirement.',
  [('Patient investors', 'You can wait through a quiet spell.'), ('Balance to growth funds', 'Value often behaves differently.'), ('Goals 5 years or more', 'Cheap shares can stay cheap for a while.')],
  [('What the fund calls value', 'Methods differ between houses.'), ('Sector weights', 'Value portfolios can lean on a few sectors.'), ('Rolling returns', 'One good year says little for this style.')],
  [('Value trap', 'a cheap share may be cheap because the business is weak.'), ('Style lag', 'the approach can underperform for years.')],
  [('Value fund or contra fund?', 'Value buys what is cheap. Contra buys what is out of favour. The two often overlap.'), ('Who should invest in value funds?', 'Investors with a long horizon who can sit through periods of lagging returns.')])
P('contra-funds', E_, 'Contra Mutual Funds', 'Contra', ['Contra'], 'equity',
  'Equity funds that invest against the current market mood.',
  'A contra fund buys shares and sectors that are out of favour, on the view that the gloom is overdone. There are only a handful of schemes in this category.',
  'Returns depend on the turnaround happening. It can take years, and some companies never recover.',
  [('Contrarian investors', 'You are comfortable owning what others avoid.'), ('Goals 5 years or more', 'Turnarounds are slow.'), ('A second equity fund', 'It can offset funds that follow the trend.')],
  [('Size mix', 'Out of favour small caps are riskier than large ones.'), ('Track record through cycles', 'Look over at least 5 years.'), ('Holdings', 'Check you understand why they are unloved.')],
  [('Timing risk', 'the recovery may come late or not at all.'), ('Lagging in bull runs', 'popular shares may rise without the fund.')],
  [('What is a contra fund?', 'An equity fund that follows a contrarian strategy, buying what the market currently dislikes.'), ('Are contra funds high risk?', 'Yes, they are equity funds and can fall sharply.')])
P('dividend-yield-funds', E_, 'Dividend Yield Mutual Funds', 'Dividend Yield', ['Dividend Yield'], 'equity',
  'Equity funds investing in companies that pay relatively high dividends.',
  'A dividend yield fund picks companies whose dividends are high compared with their share price, often mature businesses with steady cash.',
  'In a growth option the dividends stay in the fund and raise the NAV. The fund itself does not promise you any regular income.',
  [('Steadier equity style', 'Dividend payers often swing a little less.'), ('Goals 5 years or more', 'It is still an equity fund.'), ('Diversifiers', 'A different tilt from growth funds.')],
  [('Sector spread', 'High dividend shares cluster in a few sectors.'), ('Total return', 'Judge the NAV growth, not the dividend alone.'), ('Expense ratio', 'Compare within the category.')],
  [('Sector concentration', 'energy, utilities and public sector shares can dominate.'), ('Dividend cuts', 'companies can reduce payouts in a weak year.')],
  [('Do dividend yield funds pay monthly income?', 'Not necessarily. For regular withdrawals, a systematic withdrawal plan is clearer.'), ('Are they safer than other equity funds?', 'They can swing less, but they are not low risk.')])
P('sectoral-funds', E_, 'Sectoral Mutual Funds', 'Sectoral', ['Sectoral Fund', 'Sectoral/ Thematic'], 'equity',
  'Equity funds that invest in a single sector.',
  'A sectoral fund keeps at least 80% in one sector, such as banking, pharma or technology. Its results rise and fall with that one industry.',
  'Sectors move in cycles. Buying after a strong run is a common way to lose money here, so decide why you want the sector, not only how it did last year.',
  [('A clear view', 'You understand the sector and why it may grow.'), ('A small slice', 'Keep it a modest part of your equity money.'), ('Long horizon', 'A sector can stay weak for years.')],
  [('Overlap with your funds', 'Broad funds may already hold the sector.'), ('Valuation of the sector', 'High prices lower future returns.'), ('Exit plan', 'Know when you would leave.')],
  [('Concentration', 'one policy change or slowdown can hit every holding.'), ('Timing', 'entry and exit points matter much more than usual.')],
  [('Sectoral or thematic fund?', 'A sectoral fund holds one sector. A thematic fund follows one idea across several sectors.'), ('How much should I put in sector funds?', 'Many advisers suggest keeping it small, often under a tenth of equity money. Your case may differ.')],
  name=r'bank|financ|pharma|health|tech|digital|infra|energy|power|auto|fmcg|consum|psu|realty|metal|transport|defence')
P('thematic-funds', E_, 'Thematic Mutual Funds', 'Thematic', ['Thematic Fund', 'Sectoral/ Thematic'], 'equity',
  'Equity funds built around one idea, across several sectors.',
  'A thematic fund keeps at least 80% in companies linked to a theme, such as manufacturing, business cycles or ESG.',
  'A theme is wider than a sector but narrower than the market. How the fund defines the theme decides what it really owns, so read the portfolio.',
  [('Believers in a theme', 'You expect it to play out over many years.'), ('Core already in place', 'Broad funds come first.'), ('High risk takers', 'Results can differ greatly from the market.')],
  [('What the theme includes', 'Definitions can be very loose.'), ('Age of the fund', 'Many themes are launched after a rally.'), ('Spread across sectors', 'More sectors means less risk.')],
  [('Theme risk', 'the idea may not work out.'), ('Crowding', 'popular themes can become expensive.')],
  [('Are thematic funds good for beginners?', 'Usually not. A diversified fund is a simpler start.'), ('How is a thematic fund taxed?', 'Like other equity funds, if it keeps 65% or more in Indian shares.')],
  notname=r'bank|financ|pharma|health|fmcg|auto\b')
P('international-funds', E_, 'International Mutual Funds', 'International', ['Overseas', 'FoF Overseas'], 'other',
  'Funds that invest in companies listed outside India.',
  'An international fund buys foreign shares, or invests in an overseas fund that does. It adds markets and businesses you cannot get from Indian shares.',
  'Returns depend on both the foreign market and the rupee. Funds sometimes stop new money when industry limits on overseas investment are reached.',
  [('Diversifiers', 'You want some money outside India.'), ('Foreign currency goals', 'Such as study or travel abroad.'), ('Long horizon', 'Five years or more.')],
  [('Which market', 'A single country fund is riskier than a global one.'), ('Total cost', 'A fund of funds adds the cost of the fund it buys.'), ('Whether it accepts money', 'Check for limits before planning a SIP.')],
  [('Currency risk', 'a stronger rupee lowers your return.'), ('Country risk', 'policy or slowdown in one market can hit hard.')],
  [('How are international funds taxed?', 'Units held over 24 months are taxed at 12.5%; shorter holdings at your slab rate. Listed ETFs differ.'), ('Can I start a SIP in an international fund?', 'Yes, where the scheme is accepting money.')])

SECTORS = [('infrastructure-funds', 'Infrastructure', r'infra', 'construction, power, roads, ports and capital goods companies', 'government spending and interest rates'),
           ('psu-funds', 'PSU', r'\bpsu\b(?!.*bank)', 'companies in which the government holds the controlling stake', 'government policy, disinvestment and commodity prices'),
           ('energy-funds', 'Energy', r'energy|power|natural res', 'oil, gas, power and renewable energy companies', 'crude oil prices, tariffs and regulation'),
           ('consumption-funds', 'Consumption', r'consum', 'companies that sell goods and services to households', 'rural demand, inflation and household incomes'),
           ('banking-funds', 'Banking', r'bank(?!.*psu)|financial', 'banks, lenders, insurers and other financial firms', 'interest rates, loan growth and bad loans'),
           ('technology-funds', 'Technology', r'tech|digital', 'software, IT services and digital businesses', 'demand from the US and Europe and the rupee')]
for slug, label, pat, holds, drivers in SECTORS:
    P(slug, E_, f'{label} Mutual Funds', label, ['Sectoral', 'Thematic'], 'equity',
      f'Equity funds focused on {holds}.',
      f'{label} funds invest mainly in {holds}. They give a concentrated stake in one part of the economy.',
      f'The main drivers are {drivers}. When these turn, most holdings move together, which is why returns swing widely from year to year.',
      [('A view on the sector', f'You expect {label.lower()} to do well over many years.'), ('A small allocation', 'Beside diversified funds, not in place of them.'), ('High risk appetite', 'Large falls should not force you to sell.')],
      [('Portfolio', 'Funds with the same label can hold quite different shares.'), ('Price you pay', 'Buying after a big rally lowers the odds.'), ('Cost and size', 'Compare expense ratio and fund size within the group.')],
      [('Concentration', 'everything depends on one area of the economy.'), ('Cycle risk', f'{drivers} can stay unfavourable for years.')],
      [(f'What drives {label.lower()} fund returns?', f'Mainly {drivers}.'), (f'Is a {label.lower()} fund suitable for a first SIP?', 'A diversified fund is usually a better start.')], name=pat)

# ------------------------------------------------------------------ debt
def debt(slug, h1, label, cats, lead, what, how, horizon, check, risk, q, a, name=None, parent=D_):
    P(slug, parent, h1, label, cats, 'debt', lead, what, how,
      [('Time you have', horizon), ('Lower swings than shares', 'You want the value to move within a narrower band.'), ('Income or parking', 'Money for a known need, or withdrawals through an SWP.')],
      [check, ('Credit quality', 'Look at the share in government and top rated paper.'), ('Expense ratio', 'It takes a bigger bite when returns are modest.')],
      [risk, ('Returns are not fixed', 'unlike a deposit, the NAV can fall.')], [(q, a), (f'How are {label.lower()} funds taxed?', 'For units bought on or after 1 April 2023, gains are taxed at your slab rate.')], name=name)


debt('gilt-funds', 'Gilt Mutual Funds', 'Gilt', ['Gilt Fund'], 'Debt funds that lend to the government.',
     'A gilt fund keeps at least 80% in government securities of any maturity. There is very little default risk, but prices move with interest rates.',
     'Government bonds often run for many years. When rates fall their prices rise strongly, and when rates rise they fall just as clearly.',
     'Three years or more.', ('Duration', 'A higher figure means bigger moves when rates change.'), ('Interest rate risk', 'the main risk, and it can be large.'),
     'Are gilt funds risk free?', 'No. The government is very unlikely to default, but the NAV falls when interest rates rise.')
debt('gilt-fund-with-10-year-constant-duration', 'Gilt Fund with 10 Year Constant Duration', 'Gilt with 10 year Constant Duration', ['10-year', '10 year'], 'Government bond funds held at about ten years.',
     'These funds keep at least 80% in government securities and hold the portfolio duration near ten years at all times.',
     'The fixed duration makes them one of the most rate sensitive debt funds. The manager cannot shorten it when rates look likely to rise.',
     'Seven years or more.', ('Your view on rates', 'This suits those who expect rates to stay flat or fall.'), ('Interest rate risk', 'high, because duration stays near ten years.'),
     'What does constant duration mean?', 'The fund keeps its sensitivity to interest rates about the same, near ten years.')
debt('overnight-funds', 'Overnight Mutual Funds', 'Overnight', ['Overnight'], 'Funds that lend for one day at a time.',
     'An overnight fund invests in securities that mature the next business day. It is the lowest risk category of debt fund.',
     'Returns follow the overnight money market rate, so they change as the Reserve Bank’s policy rate changes.',
     'A few days to a few weeks.', ('Cost', 'Holdings are alike across funds, so cost separates them.'), ('Falling rates', 'returns drop quickly when rates are cut.'),
     'Overnight or liquid fund?', 'An overnight fund carries less risk. A liquid fund holds paper up to 91 days and may earn a little more.')
debt('money-market-funds', 'Money Market Mutual Funds', 'Money Market', ['Money Market'], 'Debt funds holding paper that matures within a year.',
     'A money market fund buys treasury bills, commercial paper and certificates of deposit with up to one year to run.',
     'The short maturity limits price swings, though they are a little larger than in liquid funds.',
     'Three months to a year.', ('Issuers', 'See which banks and companies the fund lends to.'), ('Credit risk', 'a default in short-term paper would lower the NAV.'),
     'Are money market funds better than liquid funds?', 'They lend for longer, so they may earn a little more and move a little more.')
debt('ultra-short-term-funds', 'Ultra Short Term Mutual Funds', 'Ultra Short Duration', ['Ultra Short Term', 'Ultra Short Duration'], 'Debt funds with a duration of three to six months.',
     'Formerly called ultra short duration funds, these keep the Macaulay duration between three and six months.',
     'They sit between liquid funds and longer debt: a little more return potential and a little more movement.',
     'Three to six months.', ('Exit load', 'Many have none, but check.'), ('Credit risk', 'some funds reach for return with lower rated paper.'),
     'Are ultra short term funds good for an emergency fund?', 'They can hold part of it. Liquid funds are the more usual choice.')
debt('low-duration-funds', 'Low Duration Mutual Funds', 'Low Duration', ['Ultra Short to Short', 'Low Duration'], 'Debt funds with a duration of six to twelve months.',
     'Now called ultra short to short term funds by SEBI, they keep duration between six and twelve months.',
     'Rate changes affect them more than liquid funds, but much less than medium or long term funds.',
     'Six months to a year or more.', ('Duration', 'Check where in the range the fund sits.'), ('Interest rate risk', 'modest, but present.'),
     'What is a low duration fund called now?', 'An ultra short to short term fund.')
debt('short-duration-funds', 'Short Duration Funds', 'Short Duration', ['Short Term Fund', 'Short Duration'], 'Debt funds with a duration of one to three years.',
     'Now called short term funds, these keep the portfolio duration between one and three years.',
     'They are a common choice for goals a few years away, mixing government and company bonds.',
     'One to three years.', ('Mix of bonds', 'Government, public sector and company paper carry different risks.'), ('Interest rate risk', 'a rate rise lowers the NAV.'),
     'Short duration fund or fixed deposit?', 'A deposit fixes the rate. The fund can earn more or less and can be redeemed any business day.')
debt('medium-duration-funds', 'Medium Duration Funds', 'Medium Duration', ['Medium Term Fund', 'Medium Duration'], 'Debt funds with a duration of three to four years.',
     'Now called medium term funds, these keep duration between three and four years.',
     'The longer lending adds rate risk, and several funds also take some credit risk for extra income.',
     'Three to four years.', ('Lower rated holdings', 'This category can hold a fair share of them.'), ('Rate and credit risk', 'both affect the NAV.'),
     'Who should invest in medium duration funds?', 'Those with at least three years who accept some ups and downs.')
debt('medium-to-long-duration-funds', 'Medium to Long Duration Funds', 'Medium to Long Duration', ['Medium to Long'], 'Debt funds with a duration of four to seven years.',
     'These funds keep duration between four and seven years, so interest rates strongly affect them.',
     'Falling rates help them; rising rates hurt. The manager may shorten duration within the limits SEBI allows.',
     'Four to seven years.', ('Duration', 'Compare it between funds.'), ('Interest rate risk', 'high.'),
     'Are these better than short term funds?', 'Only if you have the time and accept larger price swings.')
debt('long-duration-funds', 'Long Duration Funds', 'Long Duration', ['Long Term Fund', 'Long Duration Fund'], 'Debt funds with a duration of more than seven years.',
     'Now called long term funds, these keep duration above seven years, mostly in government bonds.',
     'They can gain a lot when rates fall and lose a lot when rates rise, more like a rate bet than a parking place.',
     'Seven years or more.', ('Your view on rates', 'The category depends on it.'), ('Interest rate risk', 'the highest among debt funds.'),
     'Can long duration funds give negative returns?', 'Yes, over months or even a year when rates rise.')
debt('corporate-bond-funds', 'Corporate Bond Mutual Funds', 'Corporate Bond', ['Corporate Bond'], 'Debt funds lending mainly to highly rated companies.',
     'A corporate bond fund keeps at least 80% in company bonds rated AA+ and above.',
     'They earn a little more than government paper for lending to strong companies. Duration varies, so rate risk differs between funds.',
     'Two to four years.', ('Duration', 'Longer funds move more.'), ('Downgrade risk', 'a rating cut lowers the NAV at once.'),
     'Are corporate bond funds safe?', 'Their holdings are highly rated, which lowers but does not remove default and rate risk.')
debt('credit-risk-funds', 'Credit Risk Debt Mutual Funds', 'Credit Risk', ['Credit Risk'], 'Debt funds that lend to lower rated companies for more income.',
     'A credit risk fund keeps at least 65% in company bonds rated below the highest grade.',
     'The extra interest pays for the chance of default. One failed borrower can wipe out months of income.',
     'Three years or more, with money you can afford to lose some of.', ('Spread of borrowers', 'No single company should be a large share.'), ('Default risk', 'the highest among debt funds.'),
     'Why do credit risk funds show higher returns?', 'They lend to weaker borrowers who pay more. The higher return comes with a real chance of loss.')
debt('banking-and-psu-funds', 'Banking and PSU Mutual Funds', 'Banking and PSU', ['Banking and PSU'], 'Debt funds lending to banks and public sector bodies.',
     'These funds keep at least 80% in debt of banks, public sector undertakings, public financial institutions and municipal bodies. They are debt funds, not funds that buy PSU shares.',
     'The borrowers are usually strong, so credit risk is low. Rate risk depends on each fund’s duration.',
     'One to three years or more.', ('Duration', 'It varies widely in this group.'), ('Interest rate risk', 'the main source of movement.'),
     'Is a banking and PSU fund the same as a PSU equity fund?', 'No. This is a debt fund. A PSU equity fund buys shares of government companies and is far riskier.')
debt('dynamic-funds', 'Dynamic Bond Mutual Funds', 'Dynamic Bond', ['Dynamic Term', 'Dynamic Bond'], 'Debt funds that change duration as rates change.',
     'Now called dynamic term funds, these can move between very short and very long bonds as the manager’s view changes.',
     'You hand the rate decision to the fund. A wrong call can leave it behind simpler categories.',
     'Three years or more.', ('Past rate calls', 'See how duration moved when rates turned.'), ('Manager risk', 'returns depend on getting rates right.'),
     'Are dynamic bond funds good when rates are falling?', 'They can be, if the manager has lengthened duration in time.')
debt('floater-funds', 'Floater Mutual Funds', 'Floater', ['Floating'], 'Debt funds holding floating rate instruments.',
     'A floater fund keeps at least 65% in instruments whose interest resets with market rates, directly or through swaps.',
     'Income rises when rates rise, which softens the price falls that hurt fixed rate funds.',
     'One year or more.', ('How the floating exposure is built', 'Bonds and swaps behave differently.'), ('Spread risk', 'the extra margin over the benchmark can change.'),
     'When do floater funds work well?', 'Usually when interest rates are rising.')
debt('sectoral-debt-funds', 'Sectoral Debt Funds', 'Sectoral Debt', ['Oriented Schemes - Sectoral'], 'Debt funds lending to one sector.',
     'A sectoral debt fund keeps at least 80% in highly rated debt of a single sector. It is a new category.',
     'Lending to one sector means a problem there touches much of the portfolio, even when each borrower is highly rated.',
     'Three years or more.', ('Which sector', 'Understand its health and regulation.'), ('Concentration', 'one sector carries the money.'),
     'Why choose a sectoral debt fund?', 'For a deliberate view on one sector’s debt. Most investors are served by broader debt funds.')
debt('target-maturity-funds', 'Target Maturity Funds', 'Target Maturity', ['Index Funds - Debt', 'Index Funds'], 'Debt index funds that mature around a set date.',
     'A target maturity fund follows a bond index whose bonds mature in a stated year, then returns the money.',
     'If you stay to maturity, rate swings along the way matter much less. Selling early exposes you to them.',
     'Until the fund’s maturity year.', ('Maturity year', 'Match it to when you need the money.'), ('Early exit risk', 'the NAV can be lower if you sell before maturity.'),
     'Is the return of a target maturity fund fixed?', 'No. It can be estimated at entry, but it is not assured.', name=r'20[2-4]\d')

# ------------------------------------------------------------------ hybrid
def hybrid(slug, h1, label, cats, tax, lead, what, how, horizon, check, risk, q, a):
    P(slug, H_, h1, label, cats, tax, lead, what, how,
      [('Time you have', horizon), ('One fund for two assets', 'You want the mix handled for you.'), ('Cautious next step', 'Between a debt fund and a pure equity fund.')],
      [check, ('Debt quality', 'The debt part can carry credit risk too.'), ('Expense ratio', 'Compare within the same category only.')],
      [risk, ('Returns are not fixed', 'the NAV can fall.')], [(q, a), (f'Are {label.lower()} funds good for SIP?', 'Yes, where the time horizon fits. Returns are not assured.')])


hybrid('arbitrage-funds', 'Arbitrage Mutual Funds', 'Arbitrage', ['Arbitrage'], 'equity', 'Funds that earn from price gaps between the cash and futures markets.',
       'An arbitrage fund buys shares and sells their futures at the same time, capturing the gap. At least 65% is in equity, but the hedge removes most market risk.',
       'Returns depend on how wide the gaps are, and behave more like short-term debt than shares. Tax follows equity rules.',
       'Three months to a year.', ('Exit load', 'Usually charged for very short holdings.'), ('Spread risk', 'thin price gaps mean low returns.'),
       'Are arbitrage funds safer than equity funds?', 'Yes, their share positions are hedged, though returns can dip over short spells.')
hybrid('dynamic-asset-allocation-funds', 'Balanced Advantage Funds (Dynamic Asset Allocation)', 'Dynamic Asset Allocation', ['Balanced Advantage', 'Dynamic Asset Allocation'], 'mixed',
       'Funds that shift between shares and debt as markets change.',
       'A balanced advantage fund, also called a dynamic asset allocation fund, can hold any mix of equity and debt, usually guided by a model.',
       'Each house uses its own model, so equity levels differ widely. Tax depends on how much Indian equity the fund holds.',
       'Three to five years or more.', ('Equity level over time', 'It shows how active the model is.'), ('Model risk', 'the shift may come at the wrong time.'),
       'Balanced advantage or aggressive hybrid?', 'A balanced advantage fund changes its mix. An aggressive hybrid fund keeps 65% to 80% in shares.')
hybrid('multi-asset-allocation-funds', 'Multi Asset Allocation Mutual Funds', 'Multi Asset Allocation', ['Multi Asset'], 'mixed', 'Funds that spread money across at least three asset classes.',
       'A multi asset fund keeps at least 10% in each of three or more assets, often shares, debt and gold or silver.',
       'Different assets tend not to fall together, which can smooth returns. The mix decides both risk and tax.',
       'Three to five years or more.', ('The actual mix', 'Two funds here can be very different.'), ('Commodity risk', 'gold and silver prices can swing.'),
       'What assets do multi asset funds hold?', 'Usually shares, bonds and gold, and some add silver or foreign shares.')
hybrid('aggressive-funds', 'Aggressive Hybrid Mutual Funds', 'Aggressive Hybrid', ['Aggressive Hybrid'], 'equity', 'Mostly equity, with a cushion of debt.',
       'An aggressive hybrid fund keeps 65% to 80% in shares and the rest in debt.',
       'The debt part softens falls a little. Equity still drives most of the result, and equity tax rules apply.',
       'Five years or more.', ('Equity style', 'Large cap leaning funds swing less.'), ('Market risk', 'it falls with shares, though usually less.'),
       'Are aggressive hybrid funds good for beginners?', 'They are a gentler start than a pure equity fund, for long goals.')
hybrid('conservative-funds', 'Conservative Hybrid Mutual Funds', 'Conservative Hybrid', ['Conservative Hybrid'], 'debt', 'Mostly debt, with a small share in equity.',
       'A conservative hybrid fund keeps 75% to 90% in debt and 10% to 25% in shares.',
       'The small equity part adds growth and some movement. These funds are generally taxed like debt funds.',
       'Three years or more.', ('Share of equity', 'Higher equity means bigger swings.'), ('Mixed risk', 'rates and shares can both hurt at once.'),
       'Do conservative hybrid funds pay monthly income?', 'Not by design. Use a systematic withdrawal plan for regular money.')
hybrid('balanced-hybrid-funds', 'Balanced Hybrid Funds', 'Balanced Hybrid', ['Balanced Hybrid'], 'mixed', 'Shares and debt in roughly equal parts.',
       'A balanced hybrid fund keeps 40% to 60% in shares and the rest in debt, with no arbitrage. Few schemes exist.',
       'The near even split gives a middle path. Fund houses could not offer both this and an aggressive hybrid fund for years, so the choice is small.',
       'Three to five years or more.', ('Current split', 'Check it in the factsheet.'), ('Limited choice', 'few funds make comparison harder.'),
       'How is it taxed?', 'With 35% to 65% in Indian shares, gains after 24 months are taxed at 12.5% and earlier ones at your slab rate.')
hybrid('equity-savings-funds', 'Equity Savings Mutual Funds', 'Equity Savings', ['Equity Savings'], 'equity', 'A blend of shares, arbitrage and debt.',
       'An equity savings fund mixes unhedged shares, hedged arbitrage positions and debt, so only part of the equity carries market risk.',
       'It aims for steadier returns than equity while usually keeping equity taxation.',
       'Three years or more.', ('Unhedged equity share', 'This is the part that carries market risk.'), ('Market and spread risk', 'both shares and price gaps matter.'),
       'Equity savings or arbitrage fund?', 'Equity savings keeps some unhedged shares, so it can earn more and fall more.')

# ------------------------------------------------------------------ others
P('etfs-funds', O_, 'Best Exchange Traded Funds (ETFs) to Invest', 'ETFs', ['Exchange Traded', 'ETF'], 'other',
  'Funds that trade on the exchange like a share.',
  'An exchange traded fund follows an index or a commodity. You buy and sell it on NSE or BSE at the market price through a Demat account.',
  'The market price can differ from the NAV, especially when few units trade. Brokerage and the buy-sell gap are part of the cost.',
  [('Demat holders', 'You already trade on an exchange.'), ('Low cost seekers', 'ETF expense ratios are usually small.'), ('Intraday control', 'You want to set the price you pay.')],
  [('Trading volume', 'Thin ETFs can be costly to enter and exit.'), ('Tracking error', 'Smaller is better.'), ('Price against NAV', 'Avoid paying a large premium.')],
  [('Liquidity risk', 'few buyers or sellers widens the price gap.'), ('Market risk', 'the ETF falls with what it tracks.')],
  [('ETF or index fund?', 'An ETF trades during the day and needs a Demat account. An index fund is bought at the day’s NAV.'), ('Can I do a SIP in an ETF?', 'Not a fund SIP. Some brokers let you place regular orders.')])
P('fund-of-funds', O_, 'Fund of Funds (FoF)', 'Fund of Funds', ['FoF', 'Fund of Funds'], 'other',
  'Mutual funds that invest in other mutual funds or ETFs.',
  'A fund of funds buys units of other schemes in India or abroad, giving access to gold, silver, global markets or a ready mix.',
  'You bear the cost of both layers, so check the total expense.',
  [('No Demat account', 'A way to hold gold or silver ETFs without one.'), ('Ready made mix', 'One purchase, several funds.'), ('Global access', 'Some invest overseas.')],
  [('What it holds', 'The underlying funds decide the risk.'), ('Total cost', 'Both layers together.'), ('Tax', 'It depends on what the fund invests in.')],
  [('Double cost', 'two layers of fees.'), ('Underlying risk', 'gold, foreign or equity holdings each behave differently.')],
  [('Are fund of funds tax efficient?', 'It depends on the underlying holdings; many are taxed differently from equity funds.'), ('Can I invest by SIP?', 'Yes, most accept a SIP.')])
P('gold-funds', 'commodity-funds', 'Gold Mutual Funds', 'Gold', ['FoF', 'Fund of Funds'], 'other',
  'Funds that invest in gold through gold ETFs.',
  'A gold fund buys units of a gold ETF, so its value follows the price of gold without you storing metal.',
  'Gold pays no income. It is often held because it can behave differently from shares.',
  [('Portfolio balance', 'A small share beside equity and debt.'), ('No storage worry', 'No making charges or lockers.'), ('SIP buyers', 'Small regular amounts are possible.')],
  [('Total cost', 'The fund adds to the ETF’s fee.'), ('Tracking', 'Compare with the gold price.'), ('Exit load', 'Some charge for early exit.')],
  [('Price risk', 'gold can fall or stay flat for years.'), ('Tracking gap', 'costs make returns trail the metal.')],
  [('Gold fund or gold ETF?', 'A gold fund needs no Demat account. An ETF trades on the exchange and usually costs less.'), ('How are gold funds taxed?', 'Units held over 24 months are taxed at 12.5%; shorter holdings at your slab rate.')],
  name=r'\bgold\b', notname=r'silver|mining')
P('silver-funds', 'commodity-funds', 'Silver Mutual Funds', 'Silver', ['FoF', 'Fund of Funds'], 'other',
  'Funds that invest in silver through silver ETFs.',
  'A silver fund buys units of a silver ETF, so its value follows the silver price.',
  'Silver is used heavily in industry, so it tends to swing more than gold.',
  [('Commodity diversifiers', 'A small part of a wider portfolio.'), ('High risk takers', 'Silver moves sharply.'), ('No storage', 'Exposure without holding bars.')],
  [('Total cost', 'Fund plus ETF.'), ('Fund size', 'Many silver funds are young.'), ('Tracking', 'Compare with the silver price.')],
  [('Price swings', 'larger than gold.'), ('Short history', 'few funds have long records.')],
  [('Silver fund or silver ETF?', 'A fund needs no Demat account; an ETF trades on the exchange.'), ('Is silver riskier than gold?', 'Its price has usually moved more.')],
  name=r'silver', notname=r'gold')
P('passive-elss-funds', O_, 'Passive ELSS Funds', 'Passive ELSS', ['ELSS', 'Index Funds'], 'equity',
  'Tax saving funds that follow an index.',
  'A passive ELSS follows an index and carries the usual three year ELSS lock-in. It qualifies under section 80C in the old tax regime.',
  'With no stock picking, the cost is usually lower than an active ELSS.',
  [('Old regime taxpayers', 'With room under section 80C.'), ('Index believers', 'You prefer market returns at low cost.'), ('3 years or more', 'The lock-in is compulsory.')],
  [('Index followed', 'It decides the risk.'), ('Tracking error', 'Smaller is better.'), ('Expense ratio', 'The main advantage.')],
  [('Lock-in', 'no exit for three years.'), ('Market risk', 'it falls with its index.')],
  [('Passive or active ELSS?', 'Passive costs less and follows an index. Active tries to beat it.'), ('Is there a deduction in the new tax regime?', 'No.')],
  name=r'(index|nifty|sensex|total market).*(elss|tax)|(elss|tax).*(index|nifty|sensex|total market)')
P('life-cycle-funds', O_, 'Life Cycle Funds', 'Life Cycle Funds', ['Life Cycle'], 'mixed',
  'Funds that grow more cautious as a target year nears.',
  'Life cycle funds are a category SEBI introduced in 2026. Each has a target year, and the mix moves from shares towards debt as it approaches.',
  'The schemes are new, so there is little or no return history yet.',
  [('A dated goal', 'Retirement or a child’s education.'), ('Hands off investors', 'The mix changes without your action.'), ('Long horizon', 'Five years or more.')],
  [('Target year', 'Match it to your goal.'), ('Glide path', 'See how fast equity falls.'), ('Exit load', 'Read the early exit terms.')],
  [('New category', 'no long record to judge.'), ('Market risk', 'equity heavy in early years.')],
  [('What replaced retirement and children’s funds?', 'SEBI ended those categories in 2026 and introduced life cycle funds.'), ('How are life cycle funds taxed?', 'It depends on the mix held; check the scheme document.')])
P('childrens-funds', O_, 'Children’s Mutual Funds', 'Children’s Funds', ['Children'], 'mixed',
  'Schemes once sold for a child’s future goals.',
  'Children’s funds were solution oriented schemes with a lock-in of five years or until the child turned adult.',
  'SEBI ended the category in 2026. Existing schemes are to be merged into other funds, so check the notice from your fund house.',
  [('Existing investors', 'You hold one and want to know what changes.'), ('Planning for a child', 'Any diversified fund can serve the goal.'), ('Long horizon', 'Education is often ten years away.')],
  [('Your fund house’s notice', 'It says where the scheme moves.'), ('New mix and risk', 'Compare with your plan.'), ('Alternatives', 'Index, flexi cap or life cycle funds.')],
  [('Scheme changes', 'a merger can change the risk.'), ('Market risk', 'equity heavy schemes can fall.')],
  [('Are children’s mutual funds discontinued?', 'The category was ended by SEBI in 2026.'), ('Which fund can I use for my child instead?', 'Choose by time horizon and risk, not by the label.')],
  notice='SEBI ended this category in 2026. These schemes are shown for existing investors.')
P('retirement-funds', O_, 'Retirement Mutual Funds', 'Retirement Funds', ['Retirement'], 'mixed',
  'Schemes once sold for retirement saving.',
  'Retirement funds were solution oriented schemes with a lock-in of five years or until retirement age.',
  'SEBI ended the category in 2026. Existing schemes are to be merged into other funds, so read your fund house’s notice.',
  [('Existing investors', 'You hold one and want to know what changes.'), ('Retirement savers', 'Diversified or life cycle funds can serve the goal.'), ('Long horizon', 'Often ten years or more.')],
  [('Your fund house’s notice', 'It says where the scheme moves.'), ('New mix and risk', 'Compare with your plan.'), ('Other options', 'NPS, PPF and diversified funds.')],
  [('Scheme changes', 'a merger can change the risk.'), ('Market risk', 'equity heavy schemes can fall.')],
  [('Are retirement funds discontinued?', 'The category was ended by SEBI in 2026.'), ('How can I plan retirement with mutual funds?', 'A SIP in diversified funds during working years, then a systematic withdrawal plan.')],
  notice='SEBI ended this category in 2026. These schemes are shown for existing investors.')

# hubs: every sub category together, filtered by kind
HUBS = [dict(slug='equity-funds', parent='', h1='Equity Mutual Funds', label=None, cats=['Equity Scheme'], tax='equity', path='/mutual-funds/equity-funds',
             lead='Funds that invest mainly in company shares.',
             what='An equity fund keeps at least 65% in shares. The category you choose decides company size, style and how concentrated the portfolio is.',
             how='Equity can deliver higher long-term growth than debt, with much larger falls on the way. Match the sub category to your horizon and your nerve.',
             who=[('Goals 5 years or more', 'Time lets you ride out a falling market.'), ('Growth over income', 'You want your money to grow faster than prices.'), ('Monthly SIP investors', 'A SIP spreads your buying over many prices.')],
             choose=[('Company size', 'Large caps are steadier; mid and small caps swing more.'), ('Returns over 3 and 5 years', 'One strong year says little.'), ('Expense ratio', 'A lower cost leaves more of the return with you.')],
             risks=[('Market risk', 'values can fall by a third or more in a bad year.'), ('Concentration', 'sector and theme funds rely on a few industries.'), ('Fund manager risk', 'an active fund can trail its index for years.')]),
        dict(slug='hybrid-funds', parent='', h1='Hybrid Mutual Funds', label=None, cats=['Hybrid Scheme'], tax='mixed', path='/mutual-funds/hybrid-funds',
             lead='Funds that mix shares, debt and sometimes gold.',
             what='A hybrid fund holds more than one asset class in a single scheme. The share of equity decides most of the risk and the tax.',
             how='Seven sub categories run from conservative, mostly debt, to aggressive, mostly shares, with arbitrage and multi asset funds alongside.',
             who=[('Goals 3 to 5 years away', 'Some growth, with debt to soften the falls.'), ('One fund for two assets', 'The fund keeps the mix, so you do not rebalance.'), ('First-time investors', 'A calmer start than a pure equity fund.')],
             choose=[('Share held in equity', 'It decides most of the risk, so check it first.'), ('Tax', 'Equity rules apply only at 65% or more in Indian shares.'), ('Returns by type', 'Compare a fund only with others of its own type.')],
             risks=[('Market risk', 'the equity part falls when shares fall.'), ('Interest rate and credit risk', 'the debt part can lose value too.'), ('Mixed labels', 'two hybrid funds can carry very different risk.')])]


# Further questions, keyed by the path under /mutual-funds, worded the way people search.
MORE = {
    '/index-funds': [('Which are the top performing index funds?', 'Index funds that follow the same index earn nearly the same return, so the best performing index mutual funds are usually those tracking the strongest index of the period, at the lowest cost. Compare top index mutual funds only within one index.')],
    '/equity-funds/elss-funds': [('Are ELSS funds the same as tax saving mutual funds?', 'Yes. ELSS is the mutual fund category that qualifies for the tax deduction, under the old tax regime only. Money in it is locked in for 3 years.')],
    '/debt-funds/liquid-funds': [('Which are the top liquid mutual funds?', 'The best performing liquid mutual funds differ by only a little, as they hold similar short-term securities. Compare top liquid mutual funds by expense ratio, fund size and the credit quality of their holdings.')],
    '/hybrid-funds/dynamic-asset-allocation-funds': [('How do I choose among dynamic asset allocation mutual funds?', 'The best dynamic asset allocation funds are not simply those with the highest return. Check how far each one moves between equity and debt, how it fell in weak markets, and what it costs.')],
    '/equity-funds': [('How do I compare top equity mutual funds?', 'Compare an equity MF only with others in its own category, over 3 and 5 years. Then check the expense ratio, fund size and how much the fund fell when the market fell.')],
    '/etfs-funds': [('Which is the best ETF to invest in?', 'There is no single best ETF. Choose the index or asset first, then compare the expense ratio, trading volume and how close the market price stays to the NAV. The best ETF funds for one goal can be a poor fit for another, so lists of the best ETFs to invest in are only a starting point.'),
                    ('How do I pick the best ETF to buy now?', 'Look for enough daily trading, a small gap between the buying and selling price and a low tracking error. You need a Demat account to buy an ETF.')],
    '/hybrid-funds/multi-asset-allocation-funds': [('How do I compare the best multi asset mutual funds?', 'A multi allocation fund, more fully a multi asset allocation fund, holds at least three asset classes. Compare the mix each one actually holds, its cost and its returns over 3 years or more.')],
    '/debt-funds/gilt-funds': [('Which are the best performing gilt funds?', 'The ranking changes with interest rates: gilt funds with longer maturities tend to lead when rates fall and trail when rates rise. Look at more than one period.')],
    '/hybrid-funds': [('How do I compare top hybrid mutual funds?', 'Start with the type, because the share of equity decides most of the risk. Then compare funds of that type by 3 year return, cost and size.')],
    '/debt-funds/banking-and-psu-funds': [('Are banking and PSU debt funds the same as banking funds or PSU funds?', 'No. These are debt funds that lend to banks and public sector companies. Searches for the best banking mutual funds, best banking funds, best PSU mutual funds or best PSU funds usually mean equity funds that buy shares of those companies, which carry far more risk.')],
    '/childrens-funds': [('Which are the best mutual funds for minors?', 'A child can hold almost any mutual fund through a parent or guardian, so the choice is not limited to children’s mutual funds. Pick by the years left until the money is needed. Older children’s funds came with a lock-in.')],
    '/equity-funds/large-and-midcap-funds': [('How do I choose the best large and mid cap fund?', 'Every large and mid cap fund holds at least 35% in large companies and 35% in mid-sized ones. To judge the best large and midcap fund for you, compare 3 and 5 year returns, falls in weak markets and cost.')],
    '/debt-funds/ultra-short-term-funds': [('How do I choose the best ultra short duration fund?', 'Compare the credit quality of the holdings first, then the expense ratio and returns. A higher return here can mean lower-rated borrowers.')],
    '/hybrid-funds/conservative-funds': [('Who are conservative mutual funds for?', 'Investors who want mostly debt with a small share of equity. The best conservative mutual funds keep credit risk low and costs modest, and they can still fall in a weak market.')],
    '/debt-funds/credit-risk-funds': [('What should I check before picking the best credit risk funds?', 'Credit risk mutual funds lend to lower-rated companies for a higher yield. Before choosing a top credit risk fund, check how much it holds in any one borrower, its past write-offs and its size. The best credit risk mutual funds by return are not always the safest.')],
    '/debt-funds/dynamic-funds': [('How do I compare the best dynamic bond funds in India?', 'These funds change the maturity of their holdings as rates move, so judge them over a full rate cycle, not a single year.')],
    '/retirement-funds': [('How do I choose the best retirement mutual fund?', 'The best retirement fund for you depends on the years left. Among the best retirement funds to invest in, equity-heavy plans suit a distant retirement and debt-heavy plans a near one. Check the lock-in before comparing the best retirement mutual funds in India.')],
    '/hybrid-funds/equity-savings-funds': [('Is an equity savings fund the same as an equity saving scheme?', 'No. An equity savings fund mixes shares, arbitrage and debt. An equity saving scheme usually means ELSS, the tax saving fund with a 3 year lock-in.')],
    '/equity-funds/sectoral-funds': [('How are sectoral funds different from the best thematic mutual funds?', 'A sectoral fund stays in one industry. A thematic fund follows an idea that can cut across several industries. Both are concentrated and suit only a small part of a portfolio.')],
    '/debt-funds/money-market-funds': [('How do I compare the best money market funds in India?', 'Lists of the best money market funds today change often and the gaps are small. Compare the top performing money market funds over 1 and 3 years, with their expense ratios.')],
    '/debt-funds/long-duration-funds': [('Are long duration funds long term mutual funds to invest in?', 'Only for some goals. Their value moves sharply with interest rates, so they suit money that can stay for seven years or more.')],
}


def more(path):
    """The further questions for a page address."""
    return MORE.get(path.rstrip('/').replace('/mutual-funds', '', 1), [])
