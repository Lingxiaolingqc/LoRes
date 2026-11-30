"""Render and summarize the saved DA and VDA outputs on identical frames."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import argparse
from _common import repo_path
from _video_analysis import analyze
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cache',default='outputs/shared/video_cache/course_rollercoaster_70')
    p.add_argument('--baseline',default='outputs/part1_baseline/dav2_relative/test/course_rollercoaster_70')
    p.add_argument('--vda',default='outputs/part2_models/vda_relative/test/course_rollercoaster_70')
    p.add_argument('--output-dir',default='outputs/part2_models/video_comparison/course_rollercoaster_70/submission_analysis')
    a=p.parse_args()
    analyze(repo_path(a.cache),[repo_path(a.baseline),repo_path(a.vda)],repo_path(a.output_dir),['DA V2 Small','VDA Small'])
    print('PASS matched DA/VDA figures, video and runtime records')
if __name__=='__main__':main()
