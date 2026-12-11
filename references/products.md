# Playbooks by business type

Pick the closest one, then bend it to the user's brand: their colour replaces the style's `primary`, their pictures
replace anything generic. Two businesses of the same type should not get the same video.

| Business | Stage product | Style | New picture every | Usual length |
|---|---|---|---|---|
| [SaaS / web app](#saas--web-app) | laptop or monitor | minimal or neon | 2-2.5 s | 30 s |
| [Mobile app](#mobile-app) | phone | neon, pastel or minimal | 1.5-2 s | 15-30 s |
| [Developer tool / open source](#developer-tool--open-source) | monitor | noir | 1.5-2 s | 30 s |
| [Physical product](#physical-product) | box or model | minimal or clay | 2-3 s | 15-30 s |
| [Food and drink brand](#food-and-drink-brand) | can, bottle or box | sunset or luxury | 2-3 s | 15 s |
| [Beauty / skincare](#beauty--skincare) | bottle | pastel or luxury | 2.5-3 s | 15-30 s |
| [Restaurant / cafe](#restaurant--cafe) | none | luxury or sunset | 2-2.5 s | 15 s |
| [Local service](#local-service) | none | clay or sunset | 2-2.5 s | 15-30 s |
| [Agency / consultant](#agency--consultant) | monitor or laptop for work samples | noir or minimal | 2-3 s | 30 s |
| [Course / coaching](#course--coaching) | laptop or phone | clay or minimal | 2 s | 30 s |
| [Real estate](#real-estate) | none | minimal or luxury | 3 s | 30 s |
| [Nonprofit](#nonprofit) | none | sunset or minimal | 3-4 s | 30-60 s |
| [Event](#event) | none | neon or clay | 1-2 s | 15 s |

"None" means `image` / `video` scenes and text over gradients, no Blender needed.
Stage products and moves (`orbit`, `push`, `rise`, `reveal`) are options of `blender/stage.py`.
Get a `.glb` from the user, from a CC0 library (Poly Haven), or by image-to-3D if they have it. Check the licence
before using any downloaded model.

In every playbook: numbers, prices, ratings, quotes and results appear only if the user supplied them. If a beat
needs proof they do not have, show the product doing the thing instead.

## SaaS / web app

- **Angle:** the chore they hate, then it done. "Still doing this by hand?"
- **Shots:** the old way as kinetic text; laptop `reveal` with the dashboard; two or three real screenshots, each showing one finished job; one true number (`number` text style); logo and URL.
- **Pacing:** slow enough to read the screen, at least 2.5 s on a screenshot. Whip into each new feature.
- **Voice:** calm and confident, `emotion` 0.5. Outcomes, not feature names.

## Mobile app

- **Angle:** a moment in the viewer's day where the app helps. "It's 11 pm and you're still scrolling."
- **Shots:** hook text; phone `orbit` with the home screen; two or three screen close-ups with `push`; features as a `list`; store names only for stores it is really in.
- **Pacing:** fast and thumb-stopping. Plan 9:16 first.
- **Voice:** friendly, like telling a friend.

## Developer tool / open source

- **Angle:** the command and what it does. Developers trust what they can see.
- **Shots:** the painful error or boilerplate; the one command (a real terminal capture on the monitor); its output; the real repo page; the install line held on screen.
- **Pacing:** brisk cuts, no hype words. Hold code long enough to read.
- **Voice:** dry and direct, or none.

## Physical product

- **Angle:** the one problem it ends, or how it feels to own it.
- **Shots:** a detail close-up before the whole thing; hero `orbit`; a second angle with `rise`; what is in the box as a `list`; an in-use photo if they have one; pack shot with the price if given.
- **Pacing:** medium. Let the hero shot breathe for 3 s.
- **Voice:** warm, short sentences, name the material or the one spec that matters.

## Food and drink brand

- **Angle:** taste and craving first, brand second. "Cold. Sharp. Gone in a minute."
- **Shots:** slow `reveal` of the pack with its label; ingredient words one at a time (`swap`); their flavour or lifestyle photos; the line-up; where to buy.
- **Pacing:** slow and rich, or short and punchy. Pick one. Light leaks work.
- **Voice:** sensory words. No health claims unless they supply approved wording.

## Beauty / skincare

- **Angle:** how it feels, then what is in it.
- **Shots:** `reveal` from the cap; three benefit words (`blur`); a texture or application photo; pack shot.
- **Pacing:** slow, iris transitions.
- **Voice:** soft, `emotion` 0.4. No medical or before-and-after claims they cannot back up.

## Restaurant / cafe

- **Angle:** hunger, and a reason to come this week.
- **Shots:** the best dish filling the frame; hands at work in the kitchen; two more dishes; the room with people (with their permission); name, street, opening hours, how to book.
- **Pacing:** quick food cuts, then one slower shot of the room. 9:16 first.
- **Voice:** the owner inviting you in. Their own recording beats any model here.
- **Ask for:** photos or phone clips. Without them, say the video will be much weaker.

## Local service

Cleaning, plumbing, salon, gym, repairs, moving, tutoring.

- **Angle:** the headache, then relief. "Saturday, and you're scrubbing the oven?"
- **Shots:** the problem in big text; their before and after photos; the service in three steps (`list`); a real review they provide; area served and how to book.
- **Pacing:** friendly and clear. Contact details on screen at least 3 s.
- **Voice:** neighbourly. Say the town's name.

## Agency / consultant

- **Angle:** the result a client gets, and who it is for. "Dentists: is your website losing bookings?"
- **Shots:** the client's problem; work samples on the monitor; the process in three words; a result or client logo only with permission; "Book a call".
- **Pacing:** fewer cuts, lots of space. Confidence reads as slow.
- **Voice:** first person, the founder's own recording if possible.

## Course / coaching

- **Angle:** what the student can do afterwards that they cannot do now.
- **Shots:** the stuck moment; the outcome (real student work, with permission); a lesson on a laptop or phone; the module list; start date and "Enrol".
- **Pacing:** energetic, one idea per cut.
- **Voice:** the teacher's own. No income or grade promises.

## Real estate

- **Angle:** the one thing this home has that others do not, then the tour.
- **Shots:** the best photo with the hook; exterior; three rooms in walking order; key facts (`number` for area or bedrooms); neighbourhood; agent name and how to arrange a viewing.
- **Pacing:** unhurried, slow zoom on stills, iris or cut.
- **Voice:** calm, or music only.
- **Note:** only real photos of this property, never generated or retouched rooms. Price, area and legal wording come from the agent, word for word.

## Nonprofit

- **Angle:** one person or one place, then what a single action changes.
- **Shots:** one strong photo held in silence; the problem in one plain sentence; the work being done; a figure they can source; one specific ask.
- **Pacing:** the slowest here. Let silence work.
- **Voice:** sincere and low, `emotion` 0.4. A real volunteer's recording is ideal.
- **Note:** only photos of people who consented, with extra care for children.

## Event

- **Angle:** what you will miss, and the date.
- **Shots:** name hit; date and city, huge; two or three highlights or speakers; photos from last time; "Tickets" and the URL.
- **Pacing:** fastest here, cut on the beat.
- **Voice:** hyped, `emotion` 0.8, or music and text only.

## Something else

Ask: what does the viewer see when it works? Film that. Borrow the pacing of the closest playbook.
