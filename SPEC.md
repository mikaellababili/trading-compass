# Trading Compass

## What it does

A personal recruiting tracker for breaking into trading. It holds every application, grouped by firm type, and every person linked to those firms, ranked by how much they can help. It tells Mikaella where things stand and what to do next. One web page that runs on her laptop, with data saved in the browser (localStorage). No logins, no live data.

## Three core features for tonight

1. **Applications board**
   - Each application is a card: firm, firm type, role, role type (summer, off-cycle, full-time), location, deadline, status, link, notes.
   - Firm types: Bulge bracket, Prop trading, Hedge fund, Prediction markets, Commodity house, Crypto / Web3, Fintech, Market maker, Other.
   - Statuses: To apply, Applied, Online test, Interview, Final round, Offer, Rejected.
   - Group by firm type or by status. Filter and search. Counts at the top.

2. **People board**
   - Each person is a card: name, firm (linked to an application if there is one), role, seniority, background tags (INSEAD MIM, INSEAD MBA, Greek, Swiss, EDHEC, other), how she found them, where things stand, last contact date, short notes.
   - Where things stand: To contact, Messaged, Replied, Chat booked, Chat done, Thanked, Referral asked, Referred, Gone quiet.
   - Group by firm, role or profile.
   - Sorted by a priority score that mixes two things:
     - How close they are to her: INSEAD MIM and a Greek or Swiss link score highest, then INSEAD MBA, then other shared ground.
     - How much they can help with recruiting: hiring manager, desk head or recruiter, then traders on the desk, then recent interns and analysts.

3. **Next step suggestions**
   - Every person card shows one suggested action from simple rules, for example:
     - To contact: "Send a first message, mention INSEAD and Greece."
     - Messaged, no reply after 7 days: "Nudge."
     - Chat done: "Send a thank-you within 24 hours."
     - Thanked, application open at their firm: "Ask about a referral."
     - Otherwise: "Wait."
   - Each application card shows how many people she knows at that firm, and suggests finding one if there are none.

## Done tonight looks like

She can add, edit and delete applications and people, see both boards grouped and sorted, see a next step on every person, and everything is still there after refreshing the page.

## Can wait

- Full coffee chat journal (summary, insights, topics, how she felt).
- Live suggestions of job openings, people, events and articles.
- Importing her existing Recruiting_Tracker spreadsheet.
- Events and reading list tabs.
- Calendar reminders and deadline alerts.
