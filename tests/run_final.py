from pathlib import Path
import subprocess,sys
R=Path(__file__).resolve().parent
S=['arcade314_test.py', 'community_test.py', 'daily_wisdom_test.py', 'editor_cloud_test.py', 'editor_test.py', 'export_test.py', 'fishing_alignment_test.py', 'import_ignore313_test.py', 'local_test.py', 'mastery_cloud_test.py', 'mastery_test.py', 'mobile30_pages_test.py', 'mobile30_test.py', 'new_cloud_test.py', 'new_local_test.py', 'pdf_prefix_test.py', 'personalization27_public_avatar_test.py', 'personalization27_test.py', 'planner25_cloud_test.py', 'planner25_schedule_test.py', 'planner25_test.py', 'presets313_test.py', 'rc23_test.py', 'recovery30_final_test.py', 'study24_cloud_test.py', 'study24_test.py', 'sw-unit-test.cjs', 'v211_geometry_test.py', 'v21_public_avatar_test.py', 'v22_profile_test.py', 'v22_timer_test.py', 'v22c_progress_test.py', 'v23_test.py', 'v26_test.py']
failed=[]
for test in S:
 cmd=['node' if test.endswith('.cjs') else sys.executable,str(R/test)]
 try:
  p=subprocess.run(cmd,cwd=R.parent,timeout=240)
  if p.returncode:failed.append(test)
 except subprocess.TimeoutExpired:failed.append(test)
print('Failed:',failed)
sys.exit(bool(failed))
