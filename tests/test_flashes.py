"""The flash-rate check (Dec 24): more than 3 big flashes a second can harm people with photosensitive epilepsy."""
import subprocess
import tempfile
import unittest
from pathlib import Path

from studio.vice import qc


def clip(folder, name, light):
    out = Path(folder) / name
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-f", "lavfi", "-i", "color=c=black:s=320x180:r=30:d=3",
                    "-vf", f"geq=lum='{light}':cb=128:cr=128", "-pix_fmt", "yuv420p", str(out)], check=True)
    return out


class Flashes(unittest.TestCase):
    def test_a_fast_strobe_is_caught_and_slow_or_small_ones_are_not(self):
        with tempfile.TemporaryDirectory() as d:
            fast, _ = qc.flashes(clip(d, "fast.mp4", "if(lt(mod(N,6),3),40,200)"))                 # 5 a second
            slow, _ = qc.flashes(clip(d, "slow.mp4", "if(lt(mod(N,30),15),40,200)"))               # 1 a second
            small, _ = qc.flashes(clip(d, "small.mp4", "if(lt(X,48),if(lt(mod(N,6),3),40,200),40)"))   # a 15% strip
            still, _ = qc.flashes(clip(d, "still.mp4", "90"))
        self.assertGreater(fast, 3)
        self.assertLessEqual(slow, 1.5)
        self.assertEqual((small, still), (0, 0))


if __name__ == "__main__":
    unittest.main()
