# A QA routine with a handful of phones

The scripts take pictures and count pixels. This page is about the part that finds bugs: which phones, which screens, and what to look for.

## Choose four devices, not forty

Start with your own statistics. Which screen sizes and Android versions do your users have? Then pick:

1. **The smallest screen** you still support. Most layout problems live here.
2. **The most common one.** If it breaks, everybody notices.
3. **The oldest Android version** in your support range.
4. **The longest language** you ship. For many apps that's German or Finnish, for others Russian or Portuguese.

A fifth phone with the font size turned up is worth more than ten more models. Plenty of people use larger text, and few teams test it.

With cloud phones, keep all four stopped and start them for the session. With real phones, keep them charged and give each one a label.

## Choose screens by risk

List every screen, then give each one two numbers from 1 to 3: how many users see it, and how bad it is when it's broken. Multiply.

```text
screen        users  damage  score
checkout      2      3       6
home          3      1       3
login         3      3       9
settings      1      1       1
search empty  2      2       4
```

Everything with a score of 4 or more goes into the kit. The rest gets a look before a big release. Don't forget the ugly states: no connection, empty lists, an error message, a product name with ninety characters.

## The session, forty minutes

**Before.** Same build on all phones. Same language, theme and font size as last time. Notifications off. Write the build number into the name of the folder, or into your release notes.

**Screen by screen.** Open `login` on all four phones, run `shoot.py login`, then go on to the next one. Working by screen is quicker than working by phone, because your eye compares the same thing four times in a row.

**While you're there**, look at five things the script can't judge:

1. ☐ Is the most important button reachable with a thumb?
2. ☐ Does the keyboard cover the field you're typing in?
3. ☐ Is any label cut off or wrapped in an odd place?
4. ☐ Does the text still make sense in the longest language?
5. ☐ What happens when you rotate, or leave the app and come back?

**After.** Compare with the last release, open the report, and go through the flagged pairs from the top.

![A glowing folder with picture prints sorted in three rows, a magnifying glass over one with an amber outline](../assets/qa-kit-sorted-prints.jpg)

## Reading the numbers

| Changed pixels | What it often is |
|---|---|
| under 0.1% | Cursor, small animation, anti-aliasing |
| 0.1% to 1% | One moved label or icon |
| 1% to 10% | A shifted button, a new card, a different picture |
| over 10% | Another theme, a dialog on top, or the wrong screen |

These ranges are rules of thumb for simple screens. Do a run without changing anything, once, and see what your own app produces. If two identical builds differ by 2 percent because of a carousel, stop the carousel or take the picture after it settles.

"Size changed" means the resolution isn't the same as last time. Someone replaced the phone or changed the display settings. Take a new baseline for that device.

## Writing the bug

```text
Build 4.12.0, phone-small-en (1080x2400, density 420, font 1.3)
Screen: checkout, field "Postcode"
Do: tap the field
Expected: the field stays visible above the keyboard
Seen: "Pay now" and the field are hidden, scrolling doesn't help
Every time (3 of 3)
```

Copy the device facts from `manifest.json`. They answer the developer's first three questions before they're asked.

## Release calendar for a small team

**Monday.** New build. Smoke test on the most common phone only.

**Tuesday.** Full session on four phones. Bugs written the same day.

**Wednesday and Thursday.** Fixes. Only the affected screens are photographed again.

**Friday.** No release. Compare the final build with the last public one and file the report. Ship on Monday morning, when everybody's there to look at the first reviews.

## Privacy

Use test accounts with invented names. A screenshot folder travels: into tickets, chats and slide decks. Delete runs older than two releases. If a tester used a real customer's data by accident, delete the run and take it again.

An ADB address with its code is a key to the phone. Turn ADB off when the session ends, and don't paste the connection line into a ticket.

## Where the pieces come from

I know BitBrowser's tools best, so here's how they map to this routine. BitCloudPhone provides the Android devices. BitCloudPhone-iOS does the same for iPhones, but `adb` doesn't exist there, so screenshots are taken by hand. The BitBrowser client keeps a clean browser profile for your website, and its Synchronizer scrolls several windows of that site together. BitCloudPC is a Windows desktop in the cloud for desktop software, with CloudPC Connector to reach several of them. LunaWork is a workspace for AI agents and isn't needed for any of this.

None of it is required. A drawer with two old phones and a cable will run the kit just as well.

## Questions

**Can I run it in CI?** Yes, if the runner can reach the devices and something else opens the right screen, for example your own UI tests. The scripts return 1 when a device fails or a screen needs a look.

**Why not compare against a design file?** Rendering differs too much. Comparing a release with the previous release finds what changed, which is the question on release day.

**Does it support tablets and foldables?** Any resolution works. Treat the folded and unfolded state as two devices with two names.

**The clock still triggers a difference.** Raise `--top`. High-density phones have a taller status bar.

**How do I approve a change?** Keep the new run as the baseline and delete the old one. A folder is a perfectly good approval system for a team of three.

**Is there a plan without payment for trying the browser part?** BitBrowser's free plan has 10 browser profiles. Cloud phones are billed separately.
