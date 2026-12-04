# QA — Ivy: **PASS**

167 pass · 0 warn · 0 fail · 896s

## All checks (main pose)

| check | part | status | value | limit |
|---|---|---|---|---|
| degenerate_faces | head | pass | 0.0 | 0 |
| degenerate_faces | neck | pass | 0.0 | 0 |
| degenerate_faces | top | pass | 0.0 | 0 |
| degenerate_faces | hand.L | pass | 0.0 | 0 |
| degenerate_faces | hand.R | pass | 0.0 | 0 |
| degenerate_faces | skirt | pass | 0.0 | 0 |
| degenerate_faces | leg.L | pass | 0.0 | 0 |
| degenerate_faces | leg.R | pass | 0.0 | 0 |
| degenerate_faces | shoe.L | pass | 0.0 | 0 |
| degenerate_faces | shoe.R | pass | 0.0 | 0 |
| degenerate_faces | hair | pass | 0.0 | 0 |
| degenerate_faces | hair_clip | pass | 0.0 | 0 |
| floating_parts | head | pass | 0.0 | <= 0.0017 m |
| floating_parts | neck | pass | 0.0 | <= 0.0017 m |
| floating_parts | top | pass | 0.0 | <= 0.0017 m |
| floating_parts | hand.L | pass | 0.0 | <= 0.0017 m |
| floating_parts | hand.R | pass | 0.0 | <= 0.0017 m |
| floating_parts | skirt | pass | 0.0 | <= 0.0017 m |
| floating_parts | leg.L | pass | 0.0 | <= 0.0017 m |
| floating_parts | leg.R | pass | 0.0 | <= 0.0017 m |
| floating_parts | shoe.L | pass | 0.0 | <= 0.0017 m |
| floating_parts | shoe.R | pass | 0.0 | <= 0.0017 m |
| floating_parts | hair | pass | 0.0 | <= 0.0017 m |
| floating_parts | hair_clip | pass | 0.0 | <= 0.0017 m |
| head_neck_join | neck | pass | 1.0 | >0.9 |
| neck_torso_join | neck | pass | 1.0 | >0.9 |
| hand_sleeve_join | hand.L | pass | 2e-05 | <0.002H |
| hand_clash | hand.L->head | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->top | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->hair | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->hand.R | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->skirt | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->leg.L | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->leg.R | pass | 0.0 | <= 0.0050 |
| hand_sleeve_join | hand.R | pass | 2e-05 | <0.002H |
| hand_clash | hand.R->head | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->top | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->hair | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->hand.L | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->skirt | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->leg.L | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->leg.R | pass | 0.0 | <= 0.0050 |
| arm_through_torso | top:L | pass | 0.0 | <= 0.0050 |
| arm_through_torso | top:R | pass | 0.0 | <= 0.0050 |
| skirt_poke_through | leg.L | pass | 0.0 | <0.02 |
| skirt_poke_through | leg.R | pass | 0.0 | <0.02 |
| hair_through_body | hair->top | pass | 0.0 | <= 0.015H |
| hair_inside_head | hair | pass | 0.09449 | <0.6 |
| head_into_collar | head->top | pass | 0.0 | <= 0.02H |
| ground_no_sink | all | pass | 0.00706 | >= -0.004H |
| ground_contact | shoes | pass | 0.00706 | <= 0.02H |
| symmetry | head | pass | 0.0 | <= 0.0013 |
| symmetry | neck | pass | 0.0 | <= 0.0013 |
| symmetry | top | pass | 0.0 | <= 0.0013 |
| symmetry | skirt | pass | 0.00113 | <= 0.0013 |
| symmetry_pair | hand.L/hand.R | pass | 0.0 | <= 0.0013 |
| symmetry_pair | leg.L/leg.R | pass | 0.0 | <= 0.0013 |
| symmetry_pair | shoe.L/shoe.R | pass | 0.0 | <= 0.0013 |
| proportion_height_heads | body | pass | 3.60577 | 3.2..4.5 |
| proportion_torso_to_head | body | pass | 0.62362 | 0.55..1.25 |
| proportion_hand_reach | hand.L | pass | 0.27374 | 0..0.45 leg |
| proportion_hand_reach | hand.R | pass | 0.27374 | 0..0.45 leg |
| materials_assigned | head | pass | 0.0 | 0 |
| materials_assigned | neck | pass | 0.0 | 0 |
| materials_assigned | top | pass | 0.0 | 0 |
| materials_assigned | hand.L | pass | 0.0 | 0 |
| materials_assigned | hand.R | pass | 0.0 | 0 |
| materials_assigned | skirt | pass | 0.0 | 0 |
| materials_assigned | leg.L | pass | 0.0 | 0 |
| materials_assigned | leg.R | pass | 0.0 | 0 |
| materials_assigned | shoe.L | pass | 0.0 | 0 |
| materials_assigned | shoe.R | pass | 0.0 | 0 |
| materials_assigned | hair | pass | 0.0 | 0 |
| materials_assigned | hair_clip | pass | 0.0 | 0 |
| render_missing_texture | view_000.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_000.png | pass | 0.02004 | >0.002 |
| render_exposure | view_000.png | pass | 160.05913 | 40..225 |
| render_in_frame | camera | pass | None | None |
| render_missing_texture | view_035.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_035.png | pass | 0.01937 | >0.002 |
| render_exposure | view_035.png | pass | 159.15908 | 40..225 |
| render_missing_texture | view_090.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_090.png | pass | 0.01467 | >0.002 |
| render_exposure | view_090.png | pass | 159.96723 | 40..225 |
| render_missing_texture | view_180.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_180.png | pass | 0.01783 | >0.002 |
| render_exposure | view_180.png | pass | 155.69809 | 40..225 |
| render_missing_texture | view_225.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_225.png | pass | 0.0174 | >0.002 |
| render_exposure | view_225.png | pass | 156.04851 | 40..225 |
| render_missing_texture | closeup.png | pass | 0.0 | <1e-4 |
| render_outline_present | closeup.png | pass | 0.02416 | >0.002 |
| render_exposure | closeup.png | pass | 143.25426 | 40..225 |

## Pose `rest`: 74 pass · 0 warn · 0 fail

## Files

- turnaround: `turnaround.png`
- closeup: `closeup.png`
- expressions: `expressions.png`
