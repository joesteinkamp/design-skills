# A generated picture

For every picture an image model makes. A look whose pictures page opens "The image model makes this look's picture."
has the model make it; that page gives the look's own request, its own repairs and its fallback, and this page is
the rules they share.

**Contents:** When · How it is asked for · The copy check · Count before you keep · Record it

## When

The model makes the picture, and of the parts laid over it only those SKILL.md step 4's "Who makes each part" gives
it. Type and layout stay live and in code, and every check stays a script. Why: a model's type is never type, a
layout it draws can't be moved, and a check in code measures every piece the same way.

```
Does the person have their own picture of the subject (a photograph, a render, a CAD screenshot)?
├── Yes                                                    → use it, never a generated stand-in for it.
│                                                            Record it in pic/sources.json as theirs.
└── No: does the look's pictures page open with "The image model makes this look's picture"?
    ├── Yes, and this session has an image model           → generate, by the rules below, and say so in the
    │                                                        line that delivers the piece
    ├── Yes, but no image model, no credit, or the request → the look's own tools, which that page keeps as its
    │   was refused on 3 tries                               fallback: its found picture, the one drawn in code,
    │                                                        or a picture asked of the person
    └── No: a look still on its own tools                  → that page's own order, and where it leaves the
        │                                                    choice here:
        ├── a real one under a licence that allows it      → use it. Record the maker, the page and the licence.
        └── neither
            ├── this session has an image model            → generate, by the rules below, and say so in the
            │                                                line that delivers the piece
            └── it has none                                → say so in one line and ask for a picture they may
                                                             use. Never draw a stand-in and call it the picture.
```

Why the model first (untested until a run uses it): critics read one look's light, drawn in code, as "templated or
built in code"; made again by a model with the type and layout unchanged, it looked photographed, and with originals
as references its colours moved toward the set's. Every look with a picture moved to the model on 10 Dec without
blind rounds (Charles: "no need to hill climb each of them"), so each page's request is untested until a run uses
it, and the look's own tools stay its fallback. Why 3 tries: a model's content check refused one request on 4 of 7
tries and passed the same words on the other 3.

Why real first, on a look still on its tools: a generated picture is the part of a sheet a viewer distrusts first,
and a judge who spots one stops believing the type beside it.

## How it is asked for

The request is the look's pictures page's words for this piece. What goes to the model with it (untested until a run
uses it):

```
Does the idea picked in SKILL.md step 4 ("The idea, then the swipe file") take any part of its picture from the
swipe file?
├── No, or there is no swipe file                          → the words alone
└── Yes
    ├── a piece shows a real person's face or a named      → leave it out; with none left, the words alone
    │   series' character
    └── the rest                                           → at most 3, as the model's reference images: one
                                                             followed as a whole, when the person asks for it or
                                                             the idea follows it, or each for the parts the idea
                                                             takes from it (its light, colour, grain, texture,
                                                             treatment or crop). Then the copy check
```

With references, the request says before its closing line what each one gives, by its place in the list ("Take the
light and the grain from the first reference image and the colour from the second", or "Follow the first reference
image as a whole: its composition, light, colour and treatment"), then: "Take nothing else from them, and never their
subjects, words, names, logos or signatures." This tree holds on every look, over a look page's older line that never
gives a model a reference image (SKILL.md step 4 says why).

Why references: they show the model the set's light, colour and grain, which words reach only part of the way. Why the
request names what each gives: the idea took part of each, and a model told nothing takes the arrangement too (The
copy check). Why at most 3: the test that chose references gave the model 2 or 3, and each one more is one more
subject it can carry over. Why a real face or a series' character stays out: a model given one draws it again. Why the
words must carry the look alone: whoever has no swipe file gets only them.

- **Never give an image model anyone else's picture but the swipe file's,** and never the kit's study set or a crop
  of one of its pieces: that set is there to measure against.
- **Never a real person, by name or likeness; never a real product, brand, team or magazine by name; never a living
  artist's name as a style.** A person in a generated picture does not exist, and the delivery line says so.
- **The look's pictures page decides which parts of the surface the model makes** (the light, the grain, a texture, a
  treatment) and which the look's tools make in code, as its rounds tested (untested until a run uses it). Ask the
  model for the parts the page gives it, in the page's words. Where the page says nothing, **ask for the plain
  picture, sharp, and make every treatment in code:** never ask for blur, grain, a colour grade, dots, a halftone or a
  glow you will draw yourself. Why: a baked-in treatment cannot be tuned or removed, so a page gives one to the model
  only where its rounds showed the model's closer to the set. A model made one look's light read as photographed;
  another look's treatment, made in code, carried that look, and changed least when a model made the photograph.
- **Never ask for a poster, a layout or a design.** Why: the word "poster" brings a layout with it.
- **Never ask for lettering, numbers or a logo,** and end every request with "no text, numbers, logos or watermarks
  anywhere". Why: a model's type is never type, and it stamps garble on shells and labels unasked.
- **A person is asked for candid,** unless the look's page names the pose it needs: caught mid-laugh, glancing
  back, hair across the face, hard direct flash, real skin with pores and uneven tone, no hands near the face. Why:
  judges called posed, symmetrical, evenly lit faces generated, twice, and "a stock head-thrown-back pose" once.
- **Name the light: where it comes from, and where the darkest dark sits,** in the scene's terms ("a low sun from
  the left; the darkest dark under the awning, lower right"), unless the look's pictures page names both (untested
  until a run uses it). Why: an even picture was the tell critics named most on ours (tells.md), and a request that
  names no source gives the model nothing to light from.
- **Try on the model's quick setting, and make the three you count on its best,** where it has both (GPT Image 2.6:
  Flare to try, Sunburst for the three). Why: the kept picture is what the viewer sees, and a try only has to show
  whether the words work.
- Ask at the sheet's shape and the model's largest size. Enlarge with Lanczos and no sharpening: sharpening crumples
  generated skin.

## The copy check

Every picture made with references, before the count (untested until a run uses it): blend it 50% over each reference
at the picture's size (Pillow: `Image.blend(pic.convert("RGB"), ref.convert("RGB").resize(pic.size), 0.5)`) and look
at each blend whole, 780 px wide.

```
What lands on something only that reference has?
├── its subject, or any of its words, names, logos or    → a copy, whatever the request said
│   signatures
├── a shape or an arrangement the request didn't name    → a copy
└── a composition or a treatment the request named       → the idea: the line that delivers the piece names it,
                                                           and which reference it follows
```

A copy: make the picture again. After two copies, the words alone. What two or more of the references share is the
look, never a copy.

Why: the look should travel, never another designer's piece, and references pull: in one test, every take made with a
reference holding two sunrises put its own two within 2.5% of the sheet's height of that reference's. Every take
pulled, so two copies end the references.

## Count before you keep

Make three and keep one. Open each at full size and count everything that has a known count: fingers, toes, the
joints on each finger or limb, wheels, earrings, buttons, the panes of a window. Both halves of anything symmetrical
must agree. Then look for a part the subject cannot have: a machine with toes or nails, a round dark lens on a
housing (it reads as an eye, and the machine as a creature), a shadow wearing a hat its owner is not, an earring
that is a shapeless blob, cloth that melts into lumps at an edge, lettering stamped on a surface.

Why: each of those was named by a judge as "the clearest AI tell" on a sheet that was otherwise ranked first, and
none can be argued with once seen.

What fails the count, in this order:

1. Crop it out of the sheet.
2. Fade it out before it reaches a rule or an edge (a limb that fades above the foot rule reads as a choice; one
   that crosses it reads as unfinished).
3. Paint it out from what surrounds it and put the picture's grain back.
4. Edit it once with the model: the picture as its only reference, and a request that names the one fault and keeps
   the rest ("Keep everything in this picture as it is; give the left hand five fingers"). Count the edit as a new
   take (untested until a run uses it). Why before generating again: an edit keeps what the take got right, where a
   new take brings new faults.
5. Generate again. Never keep a fault that reads on the phone copy.

## Record it

Write the picture, and each part the model made alone, into `pic/sources.json`: `file`, `"generated": true`, the
model and its setting, the full request, any edit's request, the day, and with references, `refs`: each file given, in order, with what it gave. In the
line that delivers the piece, say which picture and which parts are generated, and with references, each one and what
it gave. Never pass it off as a photograph of a real
thing or person.
