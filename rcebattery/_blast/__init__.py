"""Battery ageing models vendored from NREL BLAST-Lite.

Source: https://github.com/NatLabRockies/BLAST-Lite, commit 9915917 (BSD-3-Clause, see LICENSE and NOTICE here).
Authors of the models: Paul Gasper and Kandler Smith, NREL.

Models kept:
- ``Lfp_Gr_SonyMurata3Ah_Battery``: capacity model identified at NREL (Gasper et al. 2022,
  https://doi.org/10.1149/1945-7111/ac86a8) on the TUM calendar and cycle ageing data of Naumann et al.
  (https://doi.org/10.1016/j.est.2018.01.019, https://doi.org/10.1016/j.jpowsour.2019.227666).
- ``Lfp_Gr_250AhPrismatic``: large-format prismatic LFP cell, data in https://doi.org/10.1016/j.est.2023.109042.

Modifications, all mechanical:
- package-relative imports instead of ``blast.*``;
- ``np.trapz`` replaced by ``np.trapezoid`` (``np.trapz`` was removed from NumPy);
- the unused ``matplotlib`` import dropped;
- ``rescale_soc`` copied alone into ``functions.py`` (the original module imports optional packages).
"""

from .lfp_gr_250AhPrismatic_2019 import Lfp_Gr_250AhPrismatic
from .lfp_gr_SonyMurata3Ah_2018 import Lfp_Gr_SonyMurata3Ah_Battery

__all__ = ["Lfp_Gr_250AhPrismatic", "Lfp_Gr_SonyMurata3Ah_Battery"]
