import unittest
from monitor import CASES, OFFSETS
from sync_check import diagnose_sync as diagnose


class SyncTests(unittest.TestCase):
    def check(self, sample, expected, offsets=OFFSETS, label=None):
        result = diagnose(*sample, **offsets, ui_label=label)
        self.assertIs(type(result), str)
        self.assertEqual(result, expected)

    def test_first_matching_slide(self):
        self.check(CASES[0][1], CASES[0][2])

    def test_second_matching_slide(self):
        self.check(CASES[1][1], CASES[1][2])

    def test_shared_displacement_not_alignment(self):
        self.check(CASES[2][1], CASES[2][2])

    def test_aligned_control(self):
        self.check(CASES[3][1], CASES[3][2])

    def test_missing_anchor(self):
        self.check(CASES[4][1], CASES[4][2])

    def test_each_required_observation_can_be_missing(self):
        for sample in ((100,None,20),(100,500,None),(100,None,None),(None,None,None)):
            self.check(sample, "hold", label=100)

    def test_zero_is_known_and_normalized_zero_allowed(self):
        self.check((0,2,0),"aligned_for_check",{"tracking_offset":-2,"playback_offset":0})
        self.check((0,3,0),"tracking",{"tracking_offset":-2,"playback_offset":0})
        self.check((1,0,1),"playback",{"tracking_offset":1,"playback_offset":2})

    def test_each_direction_of_single_stream_deviation(self):
        for track,play,expected in ((9,10,"tracking"),(11,10,"tracking"),
                                    (10,9,"playback"),(10,11,"playback")):
            self.check((10,track,play),expected,{"tracking_offset":0,"playback_offset":0})

    def test_opposite_deviations_are_both(self):
        self.check((100,499,21),"both")
        self.check((100,501,19),"both")

    def test_offsets_apply_independently_without_scaling(self):
        self.check((30,20,45),"aligned_for_check",{"tracking_offset":10,"playback_offset":-15})
        self.check((30,20,44),"playback",{"tracking_offset":10,"playback_offset":-15})
        self.check((30,21,45),"tracking",{"tracking_offset":10,"playback_offset":-15})

    def test_label_value_never_overrides_truth(self):
        for label in (None,0,100,101,10**20):
            self.check((100,499,21),"both", label=label)
            self.check((100,500,20),"aligned_for_check", label=label)
            self.check((None,500,20),"hold", label=label)

    def test_exact_frames_and_label_even_on_hold(self):
        class IntChild(int):
            pass
        for value in (True,-1,1.0,"1",IntChild(1)):
            for sample in ((value,None,None),(None,value,None),(None,None,value)):
                with self.subTest(sample=sample),self.assertRaises(ValueError):
                    diagnose(*sample, **OFFSETS)
            with self.subTest(label=value),self.assertRaises(ValueError):
                diagnose(None,None,None,**OFFSETS,ui_label=value)

    def test_offsets_mandatory_and_exact_on_hold(self):
        class IntChild(int):
            pass
        for bad in (True,None,False,0., "0", IntChild(0)):
            for offsets in ({"tracking_offset": bad, "playback_offset":0},
                            {"tracking_offset":0, "playback_offset":bad}):
                with self.subTest(offsets=offsets),self.assertRaises(ValueError):
                    diagnose(None,None,None,**offsets)
        with self.assertRaises(TypeError):
            diagnose(None,None,None,tracking_offset=0)

    def test_negative_normalized_present_values_invalid_even_on_hold(self):
        for sample, offsets in (((None,399,None), OFFSETS),
                                ((0,None,0), {"tracking_offset":0,"playback_offset":-1}),
                                ((100,399,20), OFFSETS)):
            with self.subTest(sample=sample,offsets=offsets),self.assertRaises(ValueError):
                diagnose(*sample,**offsets)

    def test_big_signed_integer_exact_and_no_state(self):
        size = 10**100
        offsets = {"tracking_offset":-size, "playback_offset":size}
        self.check((size+3,2*size+3,3),"aligned_for_check",offsets)
        self.check((size+3,2*size+4,4),"both",offsets)
        self.check((None,None,3),"hold",offsets)
        self.check((size+3,2*size+3,3),"aligned_for_check",offsets)
