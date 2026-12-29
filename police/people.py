"""The officer and the six people at Lost and Found (Mac, Dec 29, 2026), dressed in Dress Up clothes -> items/career-police.webp, items/first-police.webp, police/art/person-*.webp
python3 police/people.py, then python3 police/build.py"""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, 'dress-up/tools')
import store_icons as S
from PIL import Image
S.W = 1200; S.H = round(S.W / .5294); os.makedirs('police/art', exist_ok=True)
WHO = {
  'officer': dict(top='outfit_police', shoes='shoe_dress_police', hair='hv_classicpart_mediumbrown', hat='hat_police'),
  'a': dict(top='tee_sun', bottom='shorts_denim', shoes='shoe_stripe', hair='hv_curlytop_black'),
  'b': dict(top='sweater_quarterzip_burgundy', bottom='pants_cuffed_khaki', shoes='shoe_loafer', hair='hv_buzzcut_black'),
  'c': dict(top='flannel_open_green', bottom='pants_corduroy', shoes='shoe_workboot', hair='hv_messybun_red'),
  'd': dict(top='tee_girls_teal', bottom='pants_bellbottom_darkjean', shoes='shoe_cream', hair='hv_longwaves_lightbrown'),
  'e': dict(top='shirt_stripedlong_blue', bottom='shorts_belted_khaki', shoes='shoe_running', hair='hv_feathered_blonde'),
  'f': dict(top='cardigan_twocolor_purple', bottom='pants_cuffed', shoes='shoe_yellow', hair='hv_frenchbraids_black'),
}
for k, w in WHO.items():
    p, _ = S.dress(w); p = p.crop(p.getchannel('A').point(lambda v: 255 if v > 20 else 0).getbbox()); p = p.resize((round(p.width * 906 / p.height), 906), Image.LANCZOS)
    p.save('items/career-police.webp' if k == 'officer' else f'police/art/person-{k}.webp', 'WEBP', quality=92, method=6)
p = S.img(S.ART['outfit_police']['src']); p = p.crop(p.getbbox()); p.resize((round(p.width * 440 / p.height), 440), Image.LANCZOS).save('items/first-police.webp', 'WEBP', quality=92, method=6); print('people', len(WHO))
