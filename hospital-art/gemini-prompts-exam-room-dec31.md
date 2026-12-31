# New exam room (Dec 31, 2026)
Layout: chart on a plain left wall, big patient in the middle, rolling cart with a big empty top at the front right (the game puts the tools there, large), x-ray board on the wall above the cart.

## 1. The room (new chat). Upload images/hospital-exam.jpg

```
Image 1 is the exam room from my kids' town game. Draw a new, closer picture of this room, as if we walked up to the patient. It should look made by the same artist on the same day as image 1: the same flat, soft picture-book style, the same colors, and no dark outlines.

Where everything goes:
- Left third of the picture: only plain wall, cream on top and red on the bottom, with the wood floor below it. Nothing hangs on it or stands in front of it. My game puts a big clipboard there.
- Middle: the boy from image 1, much bigger. He sits on the front edge of the exam bed and faces straight forward. From the top of his hair to his shoes, he is about three quarters as tall as the picture. Keep his short brown hair, blank face with no features, two ears showing, orange long sleeve shirt, blue pants, and dark shoes. His hands rest on the bed beside him. His whole head, chest, and both arms are in full view, with nothing in front of them.
- The exam bed: the same soft teal bed with gray metal legs, seen straight from the front. It is only a little wider than the boy, so it stays out of the left third.
- Front right: one big rolling metal cart, close to us, about one third as wide as the picture. Its top is about halfway up the picture. We look down on it a little, so the top shows as a large, flat, light gray tray with a low rim. The tray is completely empty. Below it are two plain drawers and four small wheels.
- On the wall above the cart: the wide x-ray board from image 1, bigger, with the same chest x-ray and arm bones, seen straight from the front. There is clear wall between the board and the cart, and between the board and the boy.

Keep from image 1: the cream and red walls, the coral trim, the white baseboard, one teal column at the far right edge, and the orange wood floor. Two tan hanging lights are at the very top, away from the boy's head and the x-ray board.

Leave out: the door, desk, stool, step stool, shelves, plant, bottles, clipboard, and all doctor tools.

Picture:
- wide 16:9, landscape, as high resolution as possible, crisp clean edges
- a few big, simple shapes, with straight walls and nothing bent or stretched
- the bottom edge is only plain floor and the cart's wheels
- no words, letters, numbers, or logos, and no other people
```

## 2. The other two patients (after the room is approved; a new chat for each)
Upload images/hospital-exam.jpg (the new room) first, then images/hospital-exam-grandma.jpg. Save the results as hospital-art/new/exam-close-grandma.jpg and exam-close-kid2.jpg, then rerun tools/hospital_exam_close.py, sharpen_pictures.py, and rooms_bigger.py.

```
Image 1 is the exam room from my kids' game. Image 2 shows a different patient.
Make image 1 again exactly the same, but change only the patient on the bed.
- The patient is the grandma from image 2: same curly gray hair, same blank face with no features, same skin color, same light blue cardigan over a white top, same dark pants, and same shoes.
- She sits exactly where the boy sits in image 1, the same size and in the same pose, facing straight forward. Her head is in the same place, and both ears show.
- Keep everything else exactly where it is, at the same size, shape, and color: the walls, bed, empty cart, x-ray board, lights, and floor.
- Add nothing new. No words, letters, or numbers.
```

For the second one, upload the new room, then images/hospital-exam-kid2.jpg. Use the same prompt with these two lines instead:

```
- The patient is the boy from image 2: same short dark curly hair, same blank face with no features, same dark brown skin, same green t-shirt, same dark pants, and same shoes.
- He sits exactly where the boy sits in image 1, the same size and in the same pose, facing straight forward. His head is in the same place, and both ears show.
```

## 3. The clipboard (new chat, no upload)

```
Use the New Objects skill. Draw only one thing: a big clipboard for a doctor's chart.

This picture is different from the usual angle: draw the clipboard perfectly flat, straight from the front, standing straight up, not tilted or turned.
- The board is warm medium brown with softly rounded corners. It is a little taller than it is wide: 5 parts tall and 4 parts wide.
- One large, blank, white sheet of paper covers most of the board, with an even brown border on the left, right, and bottom.
- At the top center is one wide, low, solid gray metal clip that holds the paper. The clip is one solid piece with no hole, no ring, and no loop. It is short, so it covers only a little of the paper.
- The left and right sides match exactly.

The whole clipboard is in the picture, with space around it and nothing cut off. No words, lines, letters, numbers, faces, or other objects. Plain light green background (#CFE8C9), no shadow.
```

## When adding
- Tools: recut large from hospital-art/tools-sheet.jpg and stethoscope-angles.jpg (already sharp); lay them out on the cart's tray, thermometer at least 260 wide. No new tool art needed.
- Clipboard: keep its own proportions (the old one was cut to 740 x 800 from a 662 x 832 picture, which stretched it wide). Refit the words to the paper.
- New HOSP_STEPS `at` spots, HOSP_PATIENT, HOSP_BOARD and its glow, HOSP_TOOLS places, HCH, and the room's crop (no crop needed now). Info pop-outs must still fit.
