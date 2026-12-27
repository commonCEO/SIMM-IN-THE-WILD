"""Meadow flowers after the painting: round leaf cushions with plump blossoms on them, thick grass tufts, and single blossoms in the lawn.
Two sorts of parts in one file with one shared colour picture. No light is painted in.
  POSY_Sun, _White, _Pink, _Gold, _Bell, _Dots, _Warm: bunches for any place, made by numbers in metres (POTS).
  all others: one part for each group that the painting shows (GROUPS). Every blossom, cushion and blade is written down with its place and half size
  in pixels of the painting (2048 x 1270). The builder sends a ray through the pixel and sets the thing on the cushion or on the lawn that the ray meets.
  Such a part stands right when layout.py puts it at the foot written here, with scale 1 and turn 0.
The colour of every single thing stands in posies.json. tools/posyfit.py measures it: painting against scene, blossom by blossom.
build_posies.py ../assets"""
import json, os, sys
from clay import *
from foliage import *
from campose import Cam

cam = Cam(pitch=38.0, fov=22.0, ppm=192.0)          # the camera of layout.py
VIEW = -cam.F                                       # from the scene to the eye
UP = np.array([0.0, 1.0, 0.0])
SUN = np.array([-0.45, 0.88, -0.12])                # roughly where the light comes from

# name: foot on the ground, then the things that belong to it. b: blossoms (x, y, half width, half height), c: round leaf cushions (the same numbers),
# l: leaves and blades (from x, y, to x, y, full width; a sixth word 'high': over the foot of the group instead of on the ground, or the number of the leaf it grows out of). All in pixels of the painting. A blossom with a fifth word has another shape: bell, bud
GROUPS = {
    # behind the back oak, in the shade
    'RoseShade': dict(foot=(553, 224), b=[(530, 185, 7.5, 7.5), (547, 174.5, 6.5, 6.5), (571, 175.5, 8.5, 6.5), (566, 189, 5.5, 6), (526, 201, 5, 4.6), (541, 207.5, 6.5, 5.6), (580, 204.5, 6.8, 5.6), (591, 191, 5.5, 5)],
                      c=[(552, 194, 18, 17), (536, 197, 13, 13), (573, 194, 15, 15), (555, 215, 17, 15), (538, 216, 12, 11), (574, 214, 13, 12)]),
    'LilacShade': dict(foot=(474, 262), b=[(464.5, 209, 6.8, 6.8), (443, 231, 7.5, 7), (451.5, 227, 7.5, 6.5), (459, 236, 6.5, 7.5), (476, 227, 7, 7), (481, 246, 5, 5), (482.5, 274.5, 7, 6.8), (482, 208, 6, 7)],
                       c=[(471, 245, 16, 15), (448, 243, 11, 9), (499, 253, 14, 15), (466, 264, 13, 11), (486, 262, 12, 11), (487, 233, 9, 11)], l=[(462, 275, 474, 249, 9), (470, 272, 479, 252, 7)]),
    'CoralShade': dict(foot=(588, 312), b=[(555.5, 274, 7.5, 5.8), (562, 283, 6, 5.5), (569.5, 263, 6.5, 5.5), (581, 261, 6.5, 6), (594, 273, 6, 5.5), (589, 283, 6, 5.5), (604, 277, 6.8, 5.8)],
                       c=[(577, 279, 16, 12), (575, 294, 14, 14), (592, 296, 14, 13), (611, 294, 14, 13), (599, 308, 15, 8), (573, 306, 14, 8)], l=[(577, 306, 573, 279, 6), (584, 306, 581, 280, 6)]),
    'LimeCushion': dict(foot=(521, 343), b=[(508.5, 299.5, 6, 5.5), (516.5, 299.5, 6.2, 5.8), (496, 307, 5.5, 5), (530, 304.5, 6.5, 5.5), (501.5, 318, 5.5, 4.6), (541, 318, 7, 6), (517.5, 339, 5.5, 5.5), (524, 325, 5.5, 6)],
                        c=[(508, 325, 17, 15), (497, 334, 12, 12), (520, 313, 15, 10), (536, 325, 15, 13), (546, 330, 12, 12), (514, 336, 14, 9), (530, 339, 11, 7)]),
    'GoldShade': dict(foot=(636, 256), b=[(631, 239, 5, 5), (643, 254, 5, 5), (616, 246, 5, 4), (642, 239, 4.5, 4)], c=[(630, 245, 15, 10), (643, 250, 12, 9), (617, 249, 10, 8)]),
    # the warm band between Leina and the bench
    'BandWest': dict(foot=(905, 326), b=[(885, 297, 6, 5.5), (896, 296.5, 5.2, 5.5), (911, 305, 6.5, 5.5), (883, 317.5, 6, 5), (878, 319, 5, 4.5), (902, 313.5, 5.5, 5), (921, 322, 7, 5.5), (930, 314.5, 6, 5), (946, 303.5, 6.5, 6), (953, 304, 5, 6), (949, 320.5, 7, 6)],
                     c=[(892, 308, 14, 9), (912, 316, 14, 9), (932, 323, 14, 8), (950, 312, 12, 9)]),
    'GrassTuft': dict(foot=(1006, 333), b=[(993, 274.5, 5, 6), (992.5, 281.5, 6.5, 5.5), (985.5, 286.5, 7, 6), (1008, 281, 7, 6.5), (970, 292, 5.5, 5.5), (1021, 293.5, 6.2, 6), (979, 310, 6, 6), (1000, 290.5, 7, 6)],
                      c=[(994, 309, 17, 16), (995, 321, 18, 12), (1011, 319, 12, 12), (977, 321, 10, 9), (1028, 317, 15, 13), (1040, 324, 12, 9)],
                      l=[(984, 330, 974, 317, 11), (990, 331, 985, 295, 15), (997, 332, 996, 289, 15), (1002, 331, 1008, 295, 13), (1018, 331, 1027, 303, 14), (1024, 332, 1038, 309, 13), (1030, 332, 1048, 320, 10)]),
    'PeachBand': dict(foot=(1052, 324), b=[(1032.5, 300, 7.5, 6.5), (1043, 308, 6.5, 5.6), (1051, 288.5, 5.6, 5.6), (1051, 297.5, 5.8, 5.6), (1063, 288, 7, 6.5), (1064.5, 301, 8, 6.2), (1060, 319, 8, 7)],
                      c=[(1050, 304, 13, 10), (1064, 309, 13, 10), (1046, 317, 14, 9), (1064, 321, 13, 8)]),
    'BandEast': dict(foot=(1106, 304), b=[(1095.5, 296, 7.5, 6.5), (1112, 282, 6.5, 5.5), (1091, 281, 4.6, 5.6), (1123.5, 309, 7.5, 6.5), (1105.5, 304, 5, 6)], c=[(1098, 301, 11, 6), (1113, 289, 10, 7)]),
    'DuskBack': dict(foot=(1092, 262), b=[(1064, 243.5, 6, 6), (1090, 244.5, 6.5, 6), (1097.5, 259, 5.5, 4.5), (1117, 255, 7.5, 6.5), (1074.5, 262, 5.5, 5.5), (1054, 255, 5, 4.5)], c=[(1090, 253, 14, 9), (1108, 259, 13, 8), (1069, 255, 14, 9)]),
    # the main clump behind the bench and what grows beside it
    'MainClump': dict(foot=(1204, 317), b=[(1203.5, 252.5, 7.6, 7.2), (1189, 266, 7.5, 6.5), (1217, 259.5, 7, 6.8), (1196, 276, 6.6, 5.8), (1216, 272, 7, 6.5), (1178, 281.5, 8.5, 6.5), (1221, 284.5, 6, 6), (1167.5, 297, 8.5, 6), (1195, 292, 5, 7), (1215, 305.5, 6.6, 6), (1205, 266, 7, 7)],
                      c=[(1206, 275, 15, 14), (1207, 293, 14, 14), (1190, 303, 15, 12), (1166, 306, 15, 9), (1181, 291, 12, 11), (1222, 302, 14, 11), (1203, 310, 12, 9), (1232, 268, 11, 10)]),
    'MainSide': dict(foot=(1253, 310), b=[(1244, 302, 6.5, 6), (1250, 291, 6.5, 6.4), (1266, 296, 8, 8.5), (1257.5, 273.5, 9, 4.6), (1283, 269, 8, 5.8), (1283, 293, 4.4, 6.5)], c=[(1237, 288, 13, 10), (1255, 299, 15, 10), (1272, 302, 13, 9), (1276, 277, 14, 8)]),
    'MainLow': dict(foot=(1232, 336), b=[(1241, 324, 5.6, 5.6), (1202.5, 347, 5.6, 5.6), (1268.5, 340, 5, 5)], l=[(1215, 347, 1237, 333, 8)]),
    'RearGroup': dict(foot=(1300, 264), b=[(1286, 220, 6.6, 6.6), (1281, 231, 6, 5.2), (1300, 227.5, 6, 6), (1303, 236, 6, 6), (1313, 226, 5.8, 6.2), (1316, 240, 7.2, 5.8), (1327, 227, 6, 4.6), (1263, 226, 6, 4.8)],
                      c=[(1300, 243, 18, 13), (1281, 245, 15, 12), (1321, 246, 16, 13), (1337, 241, 14, 11), (1265, 241, 14, 11), (1291, 258, 15, 9), (1314, 262, 18, 10)]),
    # at the foot of the oak behind the smith
    'RootPeach': dict(foot=(1344, 375), b=[(1330.5, 353, 5.2, 5), (1326, 364, 6, 4.6), (1342, 371, 5.6, 5.6), (1346, 353, 6.6, 6), (1357.5, 356.5, 6.6, 5), (1352, 362, 6, 5.5), (1357, 369, 7, 6.4)], c=[(1343, 363, 12, 8), (1352, 373, 12, 7)]),
    'RootGold': dict(foot=(1394, 387), b=[(1381, 368, 6, 5), (1396, 364, 6.4, 4.4), (1380, 384, 5.6, 5.4), (1389, 379, 5, 4.8), (1401, 381, 6.2, 6), (1413, 379, 6, 5)], c=[(1391, 375, 13, 7), (1405, 373, 9, 6)]),
    # beside the smith
    'SmithTuft': dict(foot=(1557, 451), b=[(1564.5, 384.5, 6.4, 6), (1544, 390.5, 6.4, 6), (1532, 401, 7.4, 5.2), (1551, 404, 6.6, 5.6), (1559.5, 399, 5.6, 6.4), (1545, 412, 6, 5), (1573, 409, 6.6, 6), (1584, 417, 6.4, 5), (1555, 411, 6, 5), (1566, 403, 4.6, 5.4)],
                      c=[(1553, 420, 16, 13), (1572, 428, 14, 12), (1556, 441, 21, 12), (1579, 443, 19, 9), (1537, 446, 13, 8)],
                      l=[(1543, 455, 1525, 406, 10), (1547, 452, 1535, 414, 8), (1530, 420, 1511, 432, 8, 0), (1535, 448, 1519, 436, 9), (1550, 440, 1547, 418, 9), (1562, 442, 1567, 416, 8), (1566, 443, 1588, 433, 8, 'high'), (1557, 446, 1556, 417, 8), (1571, 444, 1579, 420, 8), (1550, 452, 1541, 424, 8)]),
    'SmithSide': dict(foot=(1505, 392), b=[(1503, 384.5, 7, 6.4), (1514, 379, 4.6, 5)], c=[(1505, 390, 10, 6)]),
    'SmithLeaf': dict(foot=(1596, 388), b=[(1591, 379.5, 7.4, 7), (1603, 379, 6.5, 5)], c=[(1597, 385, 11, 6)]),
    'SmithLow': dict(foot=(1499, 472), b=[(1499, 467, 7.5, 5.5)], c=[(1500, 471, 8, 4)]),
    # the lawn in front of the pine
    'MeadowTop': dict(foot=(1602, 470), b=[(1588.5, 466, 7, 5.4), (1611, 458.5, 6.6, 5), (1617.5, 462, 5, 4.4), (1573, 485, 7.6, 4.2)], l=[(1604, 486, 1617, 474, 7), (1595, 489, 1596, 477, 6)]),
    'MeadowOne': dict(foot=(1622, 531), b=[(1622, 525, 4.7, 4.7)]),
    'MeadowWhite': dict(foot=(1646, 604), b=[(1622, 578.5, 6.4, 4.4), (1654, 579, 5.2, 5.4), (1622, 600.5, 4.4, 4.4), (1662, 593.5, 4.6, 4), (1667, 590.5, 4.4, 4), (1658.5, 611, 4.6, 4.6), (1680, 585, 4.6, 4), (1633.5, 595.5, 3.6, 4), (1643.5, 592.5, 3.2, 4), (1639, 604, 3.2, 4.4), (1654, 592, 4, 3.6), (1633, 567, 3.4, 3.8)],
                        l=[(1640, 617, 1629, 601, 7), (1645, 619, 1639, 597, 7), (1652, 617, 1656, 595, 7), (1636, 622, 1622, 608, 7), (1664, 618, 1671, 600, 7)]),
    'MeadowTwig': dict(foot=(1682, 579), b=[(1688, 564, 4.2, 4.2), (1676, 565, 3.6, 4.6)], l=[(1682, 580, 1676, 562, 6), (1682, 580, 1690, 562, 6)]),
    'MeadowLow': dict(foot=(1656, 660), b=[(1656, 633, 4.2, 4.2), (1658, 654, 5.8, 5.8), (1671, 654, 5.4, 5), (1641, 668.5, 4.8, 4.6), (1669, 629, 5, 3.6)]),
    'BirchWhite': dict(foot=(1590, 704), b=[(1559.5, 690, 4, 4), (1572, 681, 3.8, 4), (1572, 703.5, 4, 3.6), (1598, 700, 4.4, 3.4), (1642, 711, 4.4, 4), (1654, 707, 4.2, 3.4), (1630, 703, 4.6, 5)]),
    # in front: beside the flower bed, before the stone and above the tool bar
    'FrontRose': dict(foot=(660, 996), b=[(653, 984.5, 7, 6), (645.5, 985.5, 5, 4.6), (666, 976.5, 7, 5.6), (666, 987, 6, 4.8), (657, 992, 6, 4)], c=[(660, 990, 11, 7)]),
    'FrontPeach': dict(foot=(712, 1021), b=[(703, 989, 5.8, 4.2), (718.5, 999, 5.2, 5.8), (693.5, 1011, 5.6, 5.4), (704, 1013, 6.4, 5.6), (712, 1010, 6, 4.6), (732, 1016, 7.6, 5.6), (692, 996.5, 6.4, 5), (726, 1009, 5, 4)], c=[(706, 1007, 12, 7)]),
    'BedSide': dict(foot=(672, 1024), b=[(671, 1011, 6, 6), (675, 1019, 6, 5)]),
    'PathCream': dict(foot=(728, 929), b=[(717.5, 923.5, 4.2, 3.8), (727, 924, 4.6, 3.8), (742, 926, 4.6, 3.8)]),
    'StoneGold': dict(foot=(812, 991), b=[(804, 984.5, 5.4, 5), (823.5, 983, 5.6, 4.6)], c=[(806, 990, 10, 5), (822, 988, 9, 4)]),
    'FrontYellow': dict(foot=(917, 1022), b=[(912.8, 1014.5, 5, 4.6), (921, 1018, 5, 4.6), (925, 1031.5, 5, 4.6)]),
    'FrontCream': dict(foot=(888, 1057), b=[(905, 1048.5, 5.6, 4.8), (891, 1051, 5, 4.6), (877, 1054, 6, 3.6), (862, 1050, 4.6, 4.6), (855, 1065, 4.6, 4.4), (883, 1066, 4, 4)]),
    'FrontWhite': dict(foot=(1042, 1054), b=[(1024, 1047.5, 5.6, 5), (1036, 1040.5, 6.8, 5.8), (1054, 1031.5, 5.8, 5.4), (1057, 1044.5, 5.6, 5.4), (1063, 1045.5, 4.6, 4.8), (1034.5, 1060, 5, 5.6), (1046.5, 1056, 5, 5), (1040, 1050, 6, 5)], c=[(1042, 1051, 11, 6)]),
    # the lawn at the left
    'BerryRose': dict(foot=(515, 862), b=[(505, 851, 5, 4.6), (513, 853, 5, 4.4), (521, 855.5, 4.6, 4), (533.5, 863.5, 4.2, 3.6), (503, 858, 4, 3.4)], c=[(511, 858, 11, 5)]),
    'BerryWhite': dict(foot=(520, 910), b=[(521.8, 902.8, 5.2, 4.8), (538.5, 908, 5, 4.8), (494, 891.5, 3.8, 3.8), (490.5, 896, 3.8, 3.6), (508.5, 904, 4.4, 3.6)]),
    'BerryOne': dict(foot=(445, 919), b=[(441.5, 914.2, 5, 3.8), (450, 909, 3.6, 3)]),
    'BerryCream': dict(foot=(598, 946), b=[(593.5, 936.5, 5, 5.4), (601, 932.5, 5.4, 4.6), (609, 939, 5, 5), (582, 940, 4.6, 5), (567, 935, 5, 4)], c=[(600, 944, 12, 7)]),
    'BlueOak': dict(foot=(362, 556), b=[(335.5, 511, 6.6, 7.4, 'bell'), (366.5, 511, 7, 7.6, 'bell'), (384, 527.5, 7, 7.6, 'bell'), (358, 519, 5.6, 6.4, 'bell'), (338, 531, 5.6, 6, 'bell')], c=[(341, 546, 17, 13), (362, 545, 17, 14), (382, 547, 13, 11), (327, 541, 10, 11)],
                    l=[(333, 552, 336, 516, 6), (364, 554, 366, 516, 6), (384, 554, 383, 530, 6), (355, 552, 352, 524, 10), (373, 554, 376, 528, 9), (344, 552, 343, 524, 10), (326, 548, 325, 524, 9)]),
    'GoldOak': dict(foot=(372, 606), b=[(371, 576.5, 4.2, 4.6), (374, 585.5, 5.4, 4.8), (364, 586, 4.6, 5.6), (389, 591.5, 6, 4.2), (350.5, 589, 5, 4.6), (354, 601.5, 5.4, 4), (392.5, 603.8, 5.2, 4)], c=[(370, 594, 14, 9), (357, 598, 11, 8), (384, 598, 13, 8)]),
    'LawnOak': dict(foot=(385, 660), b=[(402.5, 634.5, 6.4, 3), (428, 656, 4.4, 4.4), (430, 644, 4.4, 4.6), (428, 668.5, 5, 3.4), (474.5, 630, 5, 4.2), (364.5, 664, 5.4, 4.8), (390, 669, 5, 4.4), (348, 675, 3.6, 3.8), (371, 680, 4, 3.2)]),
    'LawnRoot': dict(foot=(322, 692), b=[(313.5, 701, 5.6, 4.8), (315.5, 685.5, 4.4, 3.6), (306.5, 675.5, 4, 3.4), (337.5, 691, 3.6, 4.4), (351.5, 692, 3.2, 4.4), (331, 682, 4.4, 3.6), (323.5, 664.5, 3.6, 4)]),
    'LawnGlow': dict(foot=(312, 752), b=[(312.5, 741, 5, 4.8), (301.5, 728.5, 5, 3.4), (290, 734, 5.4, 4.4), (290.5, 725, 4, 3.6), (317, 750.5, 4.4, 3.4), (306, 751, 4.6, 3.6), (335, 755, 4.6, 3.8), (326, 754, 4, 3.2), (306, 758.5, 3.6, 3)]),
    'LawnFar': dict(foot=(436, 478), b=[(443, 465.5, 4, 3.6), (429, 490, 5, 5), (471, 458, 7, 4)]),
    'OakLow': dict(foot=(210, 1250), b=[(208, 1227, 7, 7), (212, 1236, 6, 6), (202, 1246, 8, 7)], c=[(222, 1240, 12, 13), (207, 1244, 13, 11)]),
    'OakLowSide': dict(foot=(266, 1246), b=[(262, 1224, 7, 6), (279, 1226, 7.4, 6), (258, 1242, 8, 6)], c=[(264, 1235, 14, 10), (281, 1234, 12, 9)]),
    # right of the tool bar, in the shade of the birch
    'GoldPack': dict(foot=(1524, 1264), near=(1524, 1264), b=[(1511, 1181.5, 8, 6), (1529, 1174.5, 8.4, 6.8), (1513.5, 1200.5, 9, 7.4), (1519, 1191, 7, 6), (1533, 1193, 8.4, 7.4), (1552, 1205, 7, 6)],
                     c=[(1521, 1192, 15, 15), (1533, 1205, 13, 12), (1514, 1212, 12, 11), (1548, 1212, 13, 11)], l=[(1518, 1265, 1511, 1212, 13), (1530, 1265, 1535, 1210, 13), (1524, 1265, 1522, 1204, 12), (1538, 1265, 1549, 1216, 10)]),
    'PalePair': dict(foot=(1568, 1254), b=[(1561, 1244, 9, 8.4), (1579, 1229.5, 6.6, 8.6)], c=[(1566, 1250, 12, 7), (1575, 1240, 9, 8)]),
    # far right and behind the pine
    'FarRight': dict(foot=(1986, 180), b=[(1959.5, 164, 7, 7.4), (1977, 156, 7, 5), (1992.5, 171.5, 8, 6.6), (2005, 157.5, 6.6, 6), (2025, 153, 6.6, 6), (2016, 161, 6, 5), (1944, 167, 6, 5)], c=[(1975, 168, 14, 9), (2008, 169, 15, 9), (2025, 165, 13, 9)]),
    'FarRightLow': dict(foot=(1974, 266), b=[(1982, 255, 6.6, 6), (1966, 262.5, 6, 4.6), (1991, 273, 6, 4.4), (1950, 260, 6, 4)], c=[(1970, 251, 16, 9), (1980, 260, 13, 8)]),
    'PineBack': dict(foot=(1590, 236), b=[(1575.5, 227, 6.6, 5.6), (1602, 227.5, 7.6, 6.4), (1608, 212, 6.6, 7)], c=[(1602, 232, 13, 8), (1576, 232, 10, 6)]),
}

SHARP = ('SmithTuft', 'MainClump', 'RootPeach', 'RootGold')        # the painting shows these clearly: finer leaves and petals


def ray(px, py):
    return cam.F + (px - 1024.0) / cam.s * cam.R - (py - 635.0) / cam.s * cam.U


def at_z(px, py, z):
    d = ray(px, py)
    return cam.C + d * (z - cam.C[2]) / d[2]


def metre(P):
    """Painting pixels per metre at a point."""
    return cam.s / cam.depth(P)


# ---------------------------------------------------------------------------------------------------------------- shapes
def oval(rows, cols):
    """A round leaf cut into rows and columns: how far along, how far out, and the triangles."""
    a = np.pi * np.arange(1, rows + 1) / (rows + 1)
    s = np.sin(np.linspace(-1, 1, cols + 1) * np.pi / 2)
    t = np.concatenate([np.repeat((1 - np.cos(a)) / 2, cols + 1), [0, 1]])
    w = np.concatenate([np.repeat(np.sin(a), cols + 1), [0, 0]])
    x = np.concatenate([np.tile(s, rows), [0, 0]])
    n, m, T = cols + 1, rows * (cols + 1), []
    for i in range(rows - 1):
        for k in range(cols):
            p = i * n + k
            T += [[p, p + 1, p + n], [p + 1, p + n + 1, p + n]]
    for k in range(cols):
        T += [[m, k + 1, k], [m + 1, m - n + k, m - n + k + 1]]
    return t, w, x, np.array(T)


OVAL = {k: oval(*k) for k in ((2, 2), (3, 2), (4, 2), (4, 4), (5, 2), (5, 4))}


class Mesh:
    def __init__(self):
        self.V, self.N, self.T, self.U, self.n = [], [], [], [], 0

    def add(self, V, N, T, u, row, face=None):
        V, N, T = np.asarray(V, float), np.asarray(N, float), np.asarray(T)
        out = (np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]) * (N[T].sum(1) if face is None else face)).sum(1) < 0
        T = np.where(out[:, None], T[:, ::-1], T)                                 # the lit side of every triangle is its front
        self.V.append(V); self.N.append(N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)); self.T.append(T + self.n)
        self.U.append(np.stack([np.clip(np.broadcast_to(u, len(V)), 0.03, 0.97), np.full(len(V), float(row))], 1))
        self.n += len(V)

    def shell(self, root, along, up, long, half, row, u=(0.1, 0.9), dome=0.35, bend=0.0, arch=0.0, ball=None, mix=0.0, cut=(3, 2), slim=0.0, glow=None, skin=False):
        """A plump oval leaf or petal: from root along, its back towards up. half: half its width. dome: how round its back is, bend: how far the tip hangs, slim: 0 oval, 1 a blade that is widest near the foot.
        skin: a second skin on its other side, for things that are also seen from behind."""
        t, w, x, T = OVAL[cut]
        along = along / np.linalg.norm(along)
        side = np.cross(along, up)
        side /= max(np.linalg.norm(side), 1e-9)
        up = np.cross(side, along)
        if slim:
            w = w * (1 - slim * 0.62 * step(0.25, 1.0, t))
        V = root + np.outer(long * t, along) + np.outer(half * w * x, side) + np.outer(dome * half * w * (1 - 1.2 * x * x) + long * (arch * 4 * t * (1 - t) - bend * t * t), up)
        f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
        f *= np.where((f @ up) < 0, -1, 1)[:, None]
        N = np.zeros_like(V)
        for k in range(3):
            np.add.at(N, T[:, k], f)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        if skin:
            self.add(V - 0.0015 * up, 0.8 * SUN - 0.4 * N, T, lerp(u[0], u[1], t), row, face=-up)
        if ball is not None:
            o = V - ball
            N = N * (1 - mix) + mix * o / np.maximum(np.linalg.norm(o, axis=1, keepdims=True), 1e-9)
        if glow is not None:
            N = 0.6 * N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9) + glow
        self.add(V, N, T, lerp(u[0], u[1], t) + 0.06 * (1 - x * x) - 0.03, row)

    def knob(self, c, axis, r, high, row, u=(0.25, 0.85), n=6, glow=0.0):
        """A small round heart."""
        A = frame(axis, (0, 0, 1) if abs(axis[1]) > 0.8 * np.linalg.norm(axis) else (0, 1, 0))
        X, Y, Z = A[:, 0], A[:, 1], A[:, 2]
        V, N, U = [c + Y * high], [Y], [u[1]]
        for k in range(n):
            o = np.cos(k * 2 * np.pi / n) * X + np.sin(k * 2 * np.pi / n) * Z
            V.append(c + o * r + Y * high * 0.35); N.append(0.7 * Y + o); U.append(u[0])
        self.add(V, np.array(N) * 0.6 + glow, [[0, 1 + (k + 1) % n, 1 + k] for k in range(n)], np.array(U), row)

    def blossom(self, c, axis, r, row, heart, rng, fine=1, glow=0.8 * UP, flat=1.0):
        """Broad round petals that lie over each other like a cushion, a second ring that closes over them, and a small heart. It is round from every side.
        fine: 0 for the very small ones in the lawn, 1, 2 for those that the painting shows clearly."""
        A = frame(axis, (0, 0, 1) if abs(axis[1]) > 0.8 * np.linalg.norm(axis) else (0, 1, 0))
        X, Y, Z = A[:, 0], A[:, 1], A[:, 2]
        n, m = (5, 0) if fine == 0 else (6, 4) if fine == 1 else (7, 5)
        cut, cut2 = ((3, 2), (2, 2)) if fine < 2 else ((4, 2), (3, 2))
        ph, low, first = rng.random() * 6.28, c - Y * r * 0.55, len(self.V)
        for ring, (k_, el, long, half, lift, bend) in enumerate(((n, 14, 0.96, 0.50 if n < 6 else 0.44, 0.0, 0.30), (m, 46, 0.66, 0.36, 0.10, 0.34))):
            for k in range(k_):
                a = ph + ring * 0.6 + 2 * np.pi * (k + 0.05 * rng.normal()) / k_
                o, e = np.cos(a) * X + np.sin(a) * Z, np.radians(el + 4 * rng.normal())
                q = r * (1 + 0.05 * rng.normal())
                self.shell(c + Y * r * lift + o * 0.05 * r, np.cos(e) * o + np.sin(e) * Y, np.cos(e) * Y - np.sin(e) * o, q * long, q * half, row, u=(0.10 + 0.22 * ring, 0.80 + 0.14 * ring), dome=0.42, bend=bend, ball=low, mix=0.50, cut=cut2 if ring else cut, glow=glow)
        self.knob(c + Y * r * (0.12 if fine == 0 else 0.42), Y, r * (0.30 if fine == 0 else 0.22), r * 0.16, heart, glow=glow)
        for k in range(first, len(self.V)):
            self.V[k] = self.V[k] - (1 - flat) * np.outer((self.V[k] - c) @ Y, Y)

    def bell(self, c, r, row, rng, tall=1.0, glow=0.4 * UP):
        """A round nodding head: light on its cap, open and a little wider below."""
        k = 9
        V, N, U = [c + [0, r * 1.02 * tall, 0]], [[0, 1, 0]], [0.95]
        for i, (h, w, u) in enumerate(((0.74, 0.62, 0.70), (0.26, 0.90, 0.42), (-0.36, 0.95, 0.28), (-0.92, 1.04, 0.12))):
            for j in range(k):
                a = j * 2 * np.pi / k + 0.2 * i
                o = np.array([np.cos(a), 0, np.sin(a)])
                V.append(c + o * r * w + [0, r * tall * (h - (0.16 if i == 3 and j % 2 else 0)), 0]); N.append(o + [0, 1.1 - 0.5 * i, 0]); U.append(u)
        T = [[0, 1 + (j + 1) % k, 1 + j] for j in range(k)]
        for i in range(3):
            for j in range(k):
                a, b = 1 + k * i + j, 1 + k * i + (j + 1) % k
                T += [[a, b, a + k], [b, b + k, a + k]]
        self.add(V, np.array(N) * 0.7 + glow, T, np.array(U), row)

    def cushion(self, c, R, row, rng, leaves=16, fine=0, soft=0.0):
        """A round pillow of plump leaves around a dark ball. The leaves hang over each other like tiles, from the crown down, and every tip stands a little free."""
        R = np.asarray(R, float)
        B, T = OVAL_BALL
        self.add(c + B * R * 0.74, B + 0.5 * soft * UP, T, 0.10 + 0.16 * (B[:, 1] > 0.3) + 0.20 * soft, row)
        m, ph = R.mean(), rng.random() * 6.28
        for i in range(leaves):
            y = 1 - (i + 0.35) / leaves * 1.42                                    # from the crown to a little below the middle
            a = ph + i * 2.39996 + 0.25 * rng.normal()
            q = np.sqrt(max(1 - y * y, 0))
            e = np.array([np.cos(a) * q, y, np.sin(a) * q])
            o = np.array([np.cos(a), 0, np.sin(a)])
            down = o * y - UP * q                                                 # over the ball, away from the crown
            turn = 0.35 * rng.normal()
            down = np.cos(turn) * down + np.sin(turn) * np.cross(e, down)
            way = down + e * (0.42 + 0.14 * rng.normal() + 0.25 * (i == 0))
            L = m * (0.72 + 0.08 * rng.normal()) * (0.86 if i < 3 else 1.0)
            lit = 0.5 + 0.5 * (e @ np.array([-0.56, 0.75, 0.35])) + 0.10 * rng.normal()      # the painter's light comes from the upper left
            u1 = lerp(lerp(0.42, 0.52, soft), lerp(0.95, 0.80, soft), np.clip(lit, 0, 1))
            self.shell(c + e * R * 0.70 - down * 0.30 * L, way, e, L, L * 0.42, row, u=(lerp(0.12, 0.34, soft), u1), dome=0.45, bend=0.16, ball=c - UP * 0.3 * m, mix=lerp(0.45, 0.70, soft), cut=(3, 2) if fine else (2, 2), glow=lerp(0.1, 0.5, soft) * UP)

    def blade(self, a, b, wide, row, rng, bow=0.10, u=(0.10, 0.90)):
        """A thick soft blade from a to b that turns its back to the eye."""
        d = b - a
        L = np.linalg.norm(d)
        self.shell(a, d, VIEW + 0.8 * UP + 0.2 * rng.normal(size=3), L, wide / 2, row, u=u, dome=0.55, arch=bow, cut=(5, 2), slim=0.55, ball=(a + b) / 2 - 0.6 * L * VIEW, mix=0.35, glow=0.5 * SUN, skin=True)

    def stem(self, a, b, wide, row):
        s = np.cross(b - a, VIEW)
        s, m = s / max(np.linalg.norm(s), 1e-9), (a + b) / 2 + UP * 0.06 * np.linalg.norm(b - a)
        self.add([a - s * wide, a + s * wide, m - s * wide * 0.8, m + s * wide * 0.8, b - s * wide * 0.7, b + s * wide * 0.7], [[0, 1, 0.3]] * 6, [[0, 1, 2], [1, 3, 2], [2, 3, 4], [3, 5, 4]], np.array([0.2, 0.2, 0.5, 0.5, 0.7, 0.7]), row)

    def arrays(self):
        return np.concatenate(self.V).astype(F32), np.concatenate(self.N).astype(F32), np.concatenate(self.T), np.concatenate(self.U)


def round_ball():
    V, T = [np.array([0, 1.0, 0])], []
    for i, h in enumerate((0.62, 0.0, -0.62)):
        for k in range(8):
            a = (k + 0.5 * i) * np.pi / 4
            q = np.sqrt(1 - h * h)
            V.append(np.array([np.cos(a) * q, h, np.sin(a) * q]))
    T = [[0, 1 + (k + 1) % 8, 1 + k] for k in range(8)]
    for i in (0, 1):
        for k in range(8):
            a, b, c, d = 1 + 8 * i + k, 1 + 8 * i + (k + 1) % 8, 9 + 8 * i + k, 9 + 8 * i + (k + 1) % 8
            T += [[a, b, c], [b, d, c]]
    return np.array(V), np.array(T)


OVAL_BALL = round_ball()

# ---------------------------------------------------------------------------------------------------------------- colours
ROWS = []                                            # base, middle and tip in linear light


def row(c, kind):
    c = np.asarray(c, float)
    if kind == 'bell':                               # a pale cap over a blue rim
        q = (c * [0.50, 0.58, 0.95], c * [0.90, 0.92, 1.08], np.minimum(c * [1.9, 1.75, 1.35] + 0.02, 1.0))
    elif kind == 'b':
        q = (c * [0.72, 0.60, 0.46], c * 0.98, np.minimum(c * 1.12 + 0.012, 1.0))
    elif kind == 'soft':
        q = (c * [0.58, 0.66, 0.62], c * 0.98, np.minimum(c * 1.22, 1.0))
    elif kind == 'blade':
        q = (c * [0.40, 0.50, 0.46], c * 0.96, np.minimum(c * 1.25, 1.0))
    else:
        q = (c * [0.34, 0.42, 0.42], c * 0.92, np.minimum(c * 1.42, 1.0))
    ROWS.append(np.clip(np.array(q), 0.0, 1.0))
    return len(ROWS) - 1


def heart_of(c):
    """The heart of a blossom: a warm yellow, but close to the petals, because the painter only hints at it."""
    c = np.asarray(c, float)
    top = 0.06 * 1.6 ** round(np.log(max(c.max(), 0.02) / 0.06) / np.log(1.6))            # a few steps of light are enough
    q = [0.90, 0.60, 0.30] if c[2] > 0.25 * c[0] else [0.92, 0.50, 0.05]                  # yellow and orange blossoms have a deeper one
    return row(lerp(c, np.array(q) * min(top, 1.0), 0.7), 'b')


def picture(most=512):
    """At most 512 colours, each with two lines or more of its own that run from the base to the tip. Neighbours are alike, so that the small versions of the picture mix nothing foreign."""
    q = np.array([linear_to_srgb(r) for r in ROWS]).reshape(len(ROWS), 9)
    c, far = [q[0]], np.abs(q - q[0]).max(1)
    while len(c) < most and far.max() > 0.008:       # the colours that lie farthest from all others first, then the middle of everything that is nearest to each
        c.append(q[int(np.argmax(far))])
        far = np.minimum(far, np.abs(q - c[-1]).max(1))
    c = np.array(c)
    for _ in range(12):
        of = np.argmin(((q[:, None] - c[None]) ** 2).sum(2), 1)
        c = np.array([q[of == k].mean(0) if (of == k).any() else c[k] for k in range(len(c))])
    way, left = [int(np.argmin(c.sum(1)))], set(range(len(c)))
    left.discard(way[0])
    while left:
        k = min(sorted(left), key=lambda j: np.abs(c[j] - c[way[-1]]).sum())
        way.append(k)
        left.discard(k)
    size, wide, n = 1024, 8, 1024 // len(way)
    place, img, u = np.empty(len(way)), np.zeros((size, wide, 3)), (np.arange(wide) + 0.5) / wide
    for y in range(size):
        r = srgb_to_linear(c[way[min(y // n, len(way) - 1)]].reshape(3, 3))
        img[y] = np.stack([np.interp(u, [0.05, 0.5, 0.95], r[:, k]) for k in range(3)], 1)
    for y, k in enumerate(way):
        place[k] = (y + 0.5) * n / size
    return np.clip(linear_to_srgb(img), 0, 1), place[of], len(way)


TONES = json.load(open(os.path.join(HERE, 'posies.json'))) if os.path.exists(os.path.join(HERE, 'posies.json')) else {}


def tone(name, kind, i):
    """The colour of one thing in linear light."""
    q = TONES.get(name, {}).get(kind)
    return np.array(q[i]) / 1000 if q and i < len(q) else np.array({'b': [0.8, 0.7, 0.5], 'c': [0.13, 0.17, 0.03], 'l': [0.2, 0.26, 0.04]}[kind])


# ---------------------------------------------------------------------------------------------------------------- parts
def spots(name):
    """Where the things of a painted group stand in the world: cushions (middle, half axes), blossoms (middle, radius, axis, cushion or None), blades (foot, tip, width)."""
    g = GROUPS[name]
    pads, heads, leaves = [], [], []
    near_z = cam.ground(*g['near'])[2] if 'near' in g else None                   # near: the whole group stands upright over this place in front of what grows there
    for px, py, rx, ry in g.get('c', []):
        s = metre(cam.ground(px, py))
        a, t = rx / s, np.radians(cam.pitch)
        b = np.sqrt(max((ry / s) ** 2 - (a * np.sin(t)) ** 2, (0.42 * a) ** 2)) / np.cos(t)
        d = min(np.sqrt(max((ry / s) ** 2 - (b * np.cos(t)) ** 2, (0.35 * a) ** 2)) / np.sin(t), a)
        pads.append((cam.ground(px, py, 0.70 * b) if near_z is None else at_z(px, py, near_z), np.array([a, b, d])))
    for px, py, rx, ry, *kind in g.get('b', []):
        d, hit, near = ray(px, py), None, None
        for k, (c, R) in enumerate(pads):
            q, e = (cam.C - c) / (R * 0.95), d / (R * 0.95)
            B, D = q @ e, (q @ e) ** 2 - (e @ e) * (q @ q - 1)
            if D > 0:
                t = (-B - np.sqrt(D)) / (e @ e)
                if hit is None or t < hit[0]:
                    hit = (t, k)
            far = np.sqrt(max(q @ q - B * B / (e @ e), 0))                        # how far beside the cushion the ray goes, 1 = at its rim
            X, Y, W, H = g['c'][k]
            if (near is None or far < near[0]) and (py < Y + 0.8 * H and abs(px - X) < 1.7 * W and Y - py < 5.0 * H):
                near = (far, k)                                                   # one that stands above a cushion belongs to it, one far beside it stands in the lawn
        if hit:
            P, on = cam.C + d * hit[0], hit[1]
        elif near:
            P, on = at_z(px, py, pads[near[1]][0][2]), near[1]
        else:
            P, on = cam.ground(px, py, 0.046), None
        r = rx / metre(P) * (0.84 if py < 365 else 0.93)
        P = P - d / np.linalg.norm(d) * 0.30 * r * (on is not None)
        q = ry / rx
        t = np.arccos(np.clip(q, 0.40, 0.985))                                    # a flat blossom that looks round, oval or narrow: turned from the eye towards the sky
        heads.append((P, r, VIEW * np.cos(t) + (UP - VIEW * (UP @ VIEW)) / np.cos(np.radians(cam.pitch)) * np.sin(t), on, q, kind[0] if kind else 'puff', rx))
    for x0, y0, x1, y1, w, *way in g.get('l', []):
        A = cam.ground(x0, y0, 0.012)
        flat = abs(y1 - y0) < 0.9 * abs(x1 - x0)
        B = cam.ground(x1, y1, 0.05) if flat else at_z(x1, y1, A[2] + 0.03)
        if way:                                                                   # 'high': it hangs or stands upright over the foot of the group, clear of the ground
            z = cam.ground(*g['foot'])[2]
            A, B = at_z(x0, y0, z), at_z(x1, y1, z + 0.03)
            if way[0] != 'high':                                                  # a number: it grows out of that leaf of the same list
                P, Q = leaves[way[0]][:2]
                s, d = (y0 - g['l'][way[0]][1]) / (g['l'][way[0]][3] - g['l'][way[0]][1]), Q - P
                o = np.cross(np.cross(d, VIEW + 0.8 * UP), d)
                A = P + s * d + 0.4 * s * (1 - s) * np.linalg.norm(d) * o / np.linalg.norm(o)
                B = at_z(x1, y1, A[2] + 0.02)
        leaves.append((A, B, w / metre(A)))
    return pads, heads, leaves


def painted(name):
    rng = np.random.default_rng(sum(map(ord, name)) * 7 + 5)
    M, foot = Mesh(), cam.ground(*GROUPS[name]['foot'])
    pads, heads, leaves = spots(name)
    mine = [tone(name, 'c', i) for i in range(len(pads))]
    for i, (c, R) in enumerate(pads):
        px = R[0] * metre(c)
        M.cushion(c - foot, R * 0.92, row(mine[i], 'c' if name in SHARP else 'soft'), rng, leaves=int(np.clip(round(0.85 * px + 4), 9, 18)), fine=int(name in SHARP), soft=0.2 if name in SHARP else 1.0)
    for i, (P, r, axis, on, tall, kind, px) in enumerate(heads):
        c = tone(name, 'b', i)
        axis = axis + 0.10 * rng.normal(size=3) * [1, 0.3, 0.5]
        green = mine[on] if on is not None else tone(name, 'g', i) if 'g' in TONES.get(name, {}) else np.array([0.15, 0.18, 0.035])
        k = row(green, 'c')
        if on is not None:
            a = pads[on][0]
            M.stem(a - foot + [0, 0.2 * pads[on][1][1], 0], P - foot + (UP * 0.75 * r if kind == 'bell' else -axis * 0.1 * r), 0.0055, k)
        else:                                                                     # a single one in the lawn, on its own short stalk with three small leaves
            a = np.array([P[0], 0.0, P[2] + 0.004])
            M.stem(a - foot, P - foot - axis * 0.1 * r, 0.0045, k)
            for j in range(3):
                w = rng.random() * 0.9 + 2.09 * j
                o = np.array([np.cos(w), 0.55, np.sin(w)])
                M.shell(a - foot + [0, 0.004, 0], o, UP - 0.4 * o, r * (0.95 + 0.2 * rng.random()), r * 0.28, k, u=(0.15, 0.62), dome=0.4, bend=0.35, cut=(2, 2))
        if kind == 'bell':
            M.bell(P - foot, r * 0.92, row(c, 'bell'), rng, tall=max(tall, 1.0) * 0.86, glow=0.5 * SUN)
        else:
            M.blossom(P - foot, axis, r, row(c, 'b'), heart_of(c), rng, fine=0 if px < 5.1 else 2 if name in SHARP and px > 5.4 else 1, glow=0.8 * SUN, flat=float(np.interp(tall, [0.70, 0.90], [0.62, 1.0])))
    for i, (A, B, w) in enumerate(leaves):
        M.blade(A - foot, B - foot, w, row(tone(name, 'l', i), 'l' if name in SHARP else 'blade'), rng)
    return M


def hue(h):
    return srgb_to_linear(np.array(hexc(h)))


WHITE, PINK, YELLOW, ORANGE, BLUE = hue('f2ebdc'), hue('e6a597'), hue('ecc234'), hue('dd8a34'), hue('9aa6d6')
LIME, OLIVE, TEAL = hue('8d9a3c'), hue('55702c'), hue('4a7460')


def pot(seed, pads, heads, r, leaf, high=0.0, blades=0, bells=False):
    """A bunch for any place, in metres. pads: middle x, z and half width of each cushion. heads: colours, from the crown outwards. high: how far the blossoms stand above the cushion."""
    rng = np.random.default_rng(seed)
    M = Mesh()
    k = row(leaf, 'c')
    for x, z, w in pads:
        M.cushion(np.array([x, 0.62 * w, z]), np.array([w, 0.86 * w, w]) * 0.86, k, rng, leaves=18)
    X = np.array(pads)
    mid, reach = np.array([X[:, 0].mean(), 0, X[:, 1].mean()]), np.max(np.hypot(X[:, 0] - X[:, 0].mean(), X[:, 1] - X[:, 1].mean()) + X[:, 2])
    for i, c in enumerate(heads):
        a, q = i * 2.39996 + 0.7 + 0.2 * rng.normal(), reach * 0.94 * np.sqrt((i + 0.25) / len(heads))
        p = mid + [np.cos(a) * q, 0, np.sin(a) * q]
        top = max(0.62 * w * 1.0 + 0.80 * w * np.sqrt(max(1 - ((p[0] - x) ** 2 + (p[2] - z) ** 2) / w ** 2, 0.02)) for x, z, w in pads)
        p[1] = top + r * 0.30 + high * (1 - 0.5 * (q / reach) ** 2)
        axis = np.array([p[0] - mid[0], 0, p[2] - mid[2]]) / reach * 0.75 + [0, 1, 0.35]
        M.stem(np.array([p[0] * 0.6, 0.02, p[2] * 0.6]), p + (UP * 0.8 * r if bells else -axis * 0.1 * r), 0.0040, k)
        if bells:
            M.bell(p, r * (1 + 0.08 * rng.normal()), row(c, 'bell'), rng, tall=0.9)
        else:
            M.blossom(p, axis, r * (1 + 0.10 * rng.normal()), row(c, 'b'), heart_of(c), rng, fine=1)
    for i in range(blades):
        a, q = i * 2.39996 + 0.4, reach * (0.35 + 0.5 * rng.random())
        o = np.array([np.cos(a), 0, np.sin(a)])
        M.shell(mid + o * q * 0.7, o * 0.45 + UP, o - UP * 0.4 + VIEW * 0.4, (0.075 + high) * (1 + 0.2 * rng.normal()), 0.0095, k, u=(0.10, 0.95), dome=0.5, bend=0.18, cut=(5, 2), slim=0.5, glow=0.4 * UP)
    return M


def strewn(seed, dots):
    """Single plump blossoms just above the grass, each with three small leaves."""
    rng = np.random.default_rng(seed)
    M = Mesh()
    k = row(LIME, 'c')
    for x, z, h, r, c in dots:
        a, p = np.array([x, 0.0, z]), np.array([x, h, z])
        M.stem(a, p, 0.0035, k)
        for j in range(3):
            w = rng.random() * 0.9 + 2.09 * j
            o = np.array([np.cos(w), 0.55, np.sin(w)])
            M.shell(a + [0, 0.004, 0], o, UP - 0.4 * o, r * 1.1, r * 0.30, k, u=(0.15, 0.62), dome=0.4, bend=0.35, cut=(2, 2))
        M.blossom(p, np.array([0.15 * rng.normal(), 1.0, 0.45]), r, row(c, 'b'), heart_of(c), rng, fine=0)
    return M


POTS = dict(
    POSY_Sun=lambda: pot(3, [(-0.045, 0.014, 0.072), (0.050, 0.010, 0.068), (0.002, -0.046, 0.074)], [ORANGE, YELLOW, WHITE, YELLOW, PINK, WHITE, WHITE, YELLOW], 0.027, LIME, high=0.022, blades=6),
    POSY_Pink=lambda: pot(5, [(-0.040, 0.0, 0.062), (0.042, 0.010, 0.060), (0.0, -0.040, 0.060)], [PINK, WHITE, PINK, WHITE, PINK, PINK, WHITE], 0.026, OLIVE, high=0.012, blades=4),
    POSY_Bell=lambda: pot(8, [(-0.040, 0.0, 0.058), (0.042, 0.006, 0.056), (0.0, -0.036, 0.060)], [BLUE, BLUE, BLUE, BLUE, BLUE, BLUE], 0.024, TEAL, high=0.030, blades=8, bells=True),
    POSY_Gold=lambda: pot(11, [(-0.030, 0.0, 0.046), (0.034, 0.008, 0.044)], [YELLOW, ORANGE, YELLOW, YELLOW, ORANGE, YELLOW], 0.020, LIME, high=0.004, blades=3),
    POSY_White=lambda: pot(14, [(-0.036, 0.0, 0.052), (0.038, 0.008, 0.050), (0.0, -0.036, 0.050)], [YELLOW, WHITE, WHITE, PINK, WHITE, WHITE, YELLOW], 0.024, LIME, high=0.006, blades=3),
    POSY_Dots=lambda: strewn(17, [(0.00, 0.00, 0.040, 0.0200, WHITE), (0.115, 0.045, 0.034, 0.0185, YELLOW), (-0.095, 0.075, 0.032, 0.0180, YELLOW), (-0.050, -0.105, 0.036, 0.0190, WHITE)]),
    POSY_Warm=lambda: strewn(19, [(0.00, 0.00, 0.036, 0.0200, ORANGE), (0.100, -0.060, 0.034, 0.0180, YELLOW), (-0.105, 0.040, 0.030, 0.0185, ORANGE), (0.045, 0.115, 0.032, 0.0175, WHITE)]))


def build():
    """Name, points, normals, triangles and places in the picture of every part, and the picture."""
    ROWS.clear()
    parts = [(name, make().arrays()) for name, make in POTS.items()] + [('POSY_' + name, painted(name).arrays()) for name in GROUPS]
    img, place, colours = picture()
    out = [(name, V, N, T, np.stack([U[:, 0], place[U[:, 1].astype(int)]], 1).astype(F32)) for name, (V, N, T, U) in parts]
    return out, img, colours


if __name__ == '__main__':
    parts, img, colours = build()
    g = Glb()
    m = g.material('posies', tex=g.image(png_bytes(img), 'posies_colours'), rough=0.95, two_sided=True)
    total = 0
    for name, V, N, T, U in parts:
        g.node(name, mesh=g.mesh(name, [g.prim(V, N, T, m, uv=U)]))
        total += len(T)
        if '-v' in sys.argv:
            print(name, len(T), 'triangles, size', np.ptp(V, 0).round(3))
    g.save(os.path.join(sys.argv[1], 'posies.glb'))
    print('posies.glb', total, 'triangles,', len(parts), 'parts,', colours, 'colours, picture', img.shape[:2])
