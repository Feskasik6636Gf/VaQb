# QA — Sunny: **FAIL**

153 pass · 0 warn · 2 fail · 242s

## Problems

| status | check | part | value | limit | note |
|---|---|---|---|---|---|
| fail | symmetry | top | 0.0014 | <= 0.0013 |  |
| fail | symmetry | top | 0.0014 | <= 0.0013 |  |

## All checks (main pose)

| check | part | status | value | limit |
|---|---|---|---|---|
| degenerate_faces | head | pass | 0.0 | 0 |
| degenerate_faces | neck | pass | 0.0 | 0 |
| degenerate_faces | top | pass | 0.0 | 0 |
| degenerate_faces | arm.L | pass | 0.0 | 0 |
| degenerate_faces | hand.L | pass | 0.0 | 0 |
| degenerate_faces | arm.R | pass | 0.0 | 0 |
| degenerate_faces | hand.R | pass | 0.0 | 0 |
| degenerate_faces | bottom_pants | pass | 0.0 | 0 |
| degenerate_faces | shoe.L | pass | 0.0 | 0 |
| degenerate_faces | shoe.R | pass | 0.0 | 0 |
| degenerate_faces | hair | pass | 0.0 | 0 |
| floating_parts | head | pass | 0.0 | <= 0.0017 m |
| floating_parts | neck | pass | 0.0 | <= 0.0017 m |
| floating_parts | top | pass | 0.0 | <= 0.0017 m |
| floating_parts | arm.L | pass | 0.0 | <= 0.0017 m |
| floating_parts | hand.L | pass | 0.0 | <= 0.0017 m |
| floating_parts | arm.R | pass | 0.0 | <= 0.0017 m |
| floating_parts | hand.R | pass | 0.0 | <= 0.0017 m |
| floating_parts | bottom_pants | pass | 0.0 | <= 0.0017 m |
| floating_parts | shoe.L | pass | 0.0 | <= 0.0017 m |
| floating_parts | shoe.R | pass | 0.0 | <= 0.0017 m |
| floating_parts | hair | pass | 0.0 | <= 0.0017 m |
| head_neck_join | neck | pass | 1.0 | >0.9 |
| neck_torso_join | neck | pass | 1.0 | >0.9 |
| hand_sleeve_join | hand.L | pass | 8e-05 | <0.002H |
| hand_clash | hand.L->head | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->top | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->hair | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->hand.R | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.L->bottom_pants | pass | 0.0 | <= 0.0050 |
| hand_sleeve_join | hand.R | pass | 8e-05 | <0.002H |
| hand_clash | hand.R->head | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->top | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->hair | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->hand.L | pass | 0.0 | <= 0.0050 |
| hand_clash | hand.R->bottom_pants | pass | 0.0 | <= 0.0050 |
| arm_through_torso | top:L | pass | 0.00023 | <= 0.0050 |
| arm_through_torso | arm.L:L | pass | 0.0 | <= 0.0050 |
| arm_through_torso | top:R | pass | 0.00023 | <= 0.0050 |
| arm_through_torso | arm.R:R | pass | 0.0 | <= 0.0050 |
| legs_cross | bottom_pants | pass | 0.0 | <= 0.01H |
| hair_through_body | hair->top | pass | 0.0 | <= 0.015H |
| hair_inside_head | hair | pass | 0.49987 | <0.6 |
| head_into_collar | head->top | pass | 0.0 | <= 0.02H |
| ground_no_sink | all | pass | -0.0 | >= -0.004H |
| ground_contact | shoes | pass | -0.0 | <= 0.02H |
| symmetry | head | pass | 0.0 | <= 0.0013 |
| symmetry | neck | pass | 0.0 | <= 0.0013 |
| symmetry | top | fail | 0.0014 | <= 0.0013 |
| symmetry | bottom_pants | pass | 0.0 | <= 0.0013 |
| symmetry_pair | arm.L/arm.R | pass | 0.0 | <= 0.0013 |
| symmetry_pair | hand.L/hand.R | pass | 0.0 | <= 0.0013 |
| symmetry_pair | shoe.L/shoe.R | pass | 0.0 | <= 0.0013 |
| proportion_height_heads | body | pass | 4.8125 | 2.8..5.6 |
| proportion_torso_to_head | body | pass | 0.918 | 0.55..1.25 |
| proportion_hand_reach | hand.L | pass | 0.14013 | 0..0.45 leg |
| proportion_hand_reach | hand.R | pass | 0.14013 | 0..0.45 leg |
| materials_assigned | head | pass | 0.0 | 0 |
| materials_assigned | neck | pass | 0.0 | 0 |
| materials_assigned | top | pass | 0.0 | 0 |
| materials_assigned | arm.L | pass | 0.0 | 0 |
| materials_assigned | hand.L | pass | 0.0 | 0 |
| materials_assigned | arm.R | pass | 0.0 | 0 |
| materials_assigned | hand.R | pass | 0.0 | 0 |
| materials_assigned | bottom_pants | pass | 0.0 | 0 |
| materials_assigned | shoe.L | pass | 0.0 | 0 |
| materials_assigned | shoe.R | pass | 0.0 | 0 |
| materials_assigned | hair | pass | 0.0 | 0 |
| render_missing_texture | view_000.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_000.png | pass | 0.06587 | >0.002 |
| render_exposure | view_000.png | pass | 180.48631 | 40..225 |
| render_in_frame | camera | pass | None | None |
| render_missing_texture | view_035.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_035.png | pass | 0.06197 | >0.002 |
| render_exposure | view_035.png | pass | 181.45648 | 40..225 |
| render_missing_texture | view_090.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_090.png | pass | 0.03668 | >0.002 |
| render_exposure | view_090.png | pass | 187.40115 | 40..225 |
| render_missing_texture | view_180.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_180.png | pass | 0.06516 | >0.002 |
| render_exposure | view_180.png | pass | 179.25891 | 40..225 |
| render_missing_texture | view_225.png | pass | 0.0 | <1e-4 |
| render_outline_present | view_225.png | pass | 0.06006 | >0.002 |
| render_exposure | view_225.png | pass | 181.11046 | 40..225 |
| render_missing_texture | closeup.png | pass | 0.0 | <1e-4 |
| render_outline_present | closeup.png | pass | 0.03538 | >0.002 |
| render_exposure | closeup.png | pass | 182.35999 | 40..225 |

## Pose `rest`: 67 pass · 0 warn · 1 fail
- fail symmetry top 0.0014 <= 0.0013 

## Files

- turnaround: `turnaround.png`
- closeup: `closeup.png`
- expressions: `expressions.png`
