import streamlit as st
import pandas as pd
from PIL import Image
from engine import ROOT, CROPS, NAMES, scan, database, groups, submit
from contextlib import closing
from datetime import datetime, timezone, timedelta

places={'Panauti':(27.584,85.515),'Banepa':(27.632,85.521),'Dhulikhel':(27.622,85.551),
        'Bhaktapur':(27.672,85.429),'Kathmandu':(27.717,85.324),'Lalitpur':(27.664,85.318),
        'Kirtipur':(27.678,85.277),'Pokhara':(28.209,83.986),'Bharatpur':(27.683,84.433)}
np_names=['ब्याक्टेरियाजन्य थोप्ले रोग','स्वस्थ जस्तो','अगौटे डढुवा','पछौटे डढुवा','स्वस्थ जस्तो',
          'ब्याक्टेरियाजन्य थोप्ले रोग','अगौटे डढुवा','पछौटे डढुवा','पातको ढुसी','सेप्टोरिया थोप्ले रोग',
          'दुई थोप्ले सुलसुले','टार्गेट स्पट','पहेंलो पात बेरिने भाइरस','मोजाइक भाइरस','स्वस्थ जस्तो']
st.set_page_config(page_title='KrishiRakshak • Nepal',page_icon='🌱',layout='wide')
st.markdown("""<style>
.block-container{max-width:1140px;padding-top:3.6rem}
.banner{background:#103f35;color:#fff;padding:25px 28px;border-radius:18px;margin-bottom:18px}
.brand{font-size:32px;letter-spacing:-1px;font-weight:750;line-height:1.35}
.kicker{font-size:11px;letter-spacing:2px;color:#c9e9a4;font-weight:700}
[data-testid=stMetric]{padding:12px 18px;border-radius:14px;background:#eaf1e8}
[data-testid=stVerticalBlockBorderWrapper]{background:white}
</style>""",unsafe_allow_html=True)
top,lang=st.columns([4,1])
top.markdown('**🌱  KrishiRakshak**　 /　 Nepal')
ne=lang.selectbox('Language',['English','नेपाली'],label_visibility='collapsed')=='नेपाली'
def t(en,np): return np if ne else en
def crop(c):return t({'Pepper':'Bell pepper'}.get(c,c),{'Tomato':'गोलभेँडा','Potato':'आलु','Pepper':'भेडे खुर्सानी'}[c])
def name(i):return t(NAMES[i],np_names[i])
st.markdown(f"""<div class="banner"><div class="kicker">FIELD NOTES　 /　 नेपाल</div>
<div class="brand">{t('Check a leaf. Share a local report.','पात जाँच्नुहोस् र स्थानीय जानकारी बाँड्नुहोस्।')}</div>
{t('Leaf screening and community observations for three crops.','तीन बालीका पातको प्रारम्भिक जाँच र सामुदायिक अवलोकन।')}</div>""",unsafe_allow_html=True)
demo=st.toggle(t('Practice mode','अभ्यास मोड'),value=True,key='practice')
st.caption(t('Sample reports stay separate. Switch off to use your own photos and local records.','अभ्यासका रिपोर्ट अलग रहन्छन्। आफ्नो फोटो र स्थानीय रिपोर्टका लागि अभ्यास मोड बन्द गर्नुहोस्।') if demo else t('Local records on this server • Only submit your own observations.','यस सर्भरका स्थानीय रिपोर्ट • आफ्नै अवलोकन मात्र पठाउनुहोस्।'))
a,b=st.tabs([t('Leaf check','पात जाँच'),t('Community map','सामुदायिक नक्सा')])
with a:
    left,right=st.columns([1,1],gap='large')
    data=None
    with left:
        st.subheader(t('1 · Choose a leaf','१ · पात छान्नुहोस्'))
        if demo:
            n=st.selectbox(t('PlantVillage sample','अभ्यासको नमुना'),range(5),format_func=lambda x:t('Tomato leaf ','गोलभेँडाको पात ')+str(x+1))
            data=(ROOT/f'samples/leaf{n}.jpg').read_bytes()
            selected='Tomato'
        else:
            selected=st.selectbox(t('Crop','बाली'),['Tomato','Potato','Pepper'],format_func=crop)
            st.caption(t('Center one leaf in daylight against a plain background.','उज्यालोमा सादा पृष्ठभूमिमा एउटा पात बीचमा राख्नुहोस्।'))
            up=st.file_uploader(t('Choose a photo','फोटो छान्नुहोस्'),type=['jpg','jpeg','png','webp'])
            if up:data=up.getvalue()
        if data:
            try:
                i,score,digest=scan(data)
            except (ValueError,OSError,Image.DecompressionBombError,SyntaxError):
                st.error(t('Use a clearer image, at least 128 pixels per side and under 20 MP.','स्पष्ट फोटो राख्नुहोस्। हरेक छेउ कम्तीमा १२८ पिक्सेल र आकार २० मेगापिक्सेल भित्र हुनुपर्छ।'))
                data=None
            else:st.image(data,width=280)
    with right:
        st.subheader(t('2 · Review the result','२ · नतिजा हेर्नुहोस्'))
        if not data:st.info(t('Your result will appear here automatically.','नतिजा यहाँ स्वतः देखिनेछ।'))
        elif CROPS[i]!=selected or score<.75:
            st.warning(t('Uncertain result or crop mismatch. Check the crop and try a clearer photo.','नतिजा अस्पष्ट छ वा बाली मिलेन। बाली जाँचेर स्पष्ट फोटो राख्नुहोस्।'))
        else:
            with st.container(border=True):
                st.caption(crop(selected)+'  /  '+t('Closest match','सबैभन्दा मिल्दो नतिजा'))
                st.subheader(name(i))
                st.progress(score,text=t('Model score','मोडेल स्कोर')+f'  {score:.1%}')
                st.caption(t('The score measures model preference, not certainty. Even unrelated photos can score highly.','यो स्कोर रोगको पुष्टि होइन। असम्बन्धित फोटोमा पनि उच्च स्कोर आउन सक्छ।'))
            if NAMES[i]=='Healthy':
                st.info(t('No supported condition matched better. Disease is still possible.','मोडेललाई पात स्वस्थ जस्तो लाग्यो। रोगको सम्भावना अझै रहन्छ।'))
            else:
                location=st.selectbox(t('Municipality','नगरपालिका'),list(places),key='place'+str(demo))
                st.caption(t('Saves municipality, result, time and an image fingerprint. No photo or GPS is saved.','नगरपालिका, नतिजा, समय र फोटोको डिजिटल पहिचान राखिन्छ। फोटो र जीपीएस राखिँदैन।'))
                if st.button(t('Add practice report','अभ्यास रिपोर्ट थप्नुहोस्') if demo else t('Submit unverified report','अपुष्ट रिपोर्ट पठाउनुहोस्'),type='primary'):
                    with closing(database(demo)) as db: ok=submit(db,digest,location,i)
                    if ok:st.success(t('Saved. Open Community map to see the update.','सुरक्षित भयो। सामुदायिक नक्सा हेर्नुहोस्।'))
                    else:st.info(t('This image was already reported.','यो फोटो पहिले नै पठाइएको छ।'))
        st.caption(t('Ask a local agricultural technician to confirm symptoms before deciding on treatment.','उपचारको निर्णय गर्नुअघि स्थानीय कृषि प्राविधिकबाट पुष्टि गराउनुहोस्।'))
with b:
    st.subheader(t('Reports in the last 7 days','पछिल्ला ७ दिनका रिपोर्ट'))
    st.caption(t('Unverified observations • Counts represent distinct images, not farms or confirmed outbreaks.','अपुष्ट अवलोकन • सङ्ख्याले फरक फोटो जनाउँछ, खेत वा पुष्टि भएका प्रकोप होइन।'))
    refresh,reset=st.columns(2)
    refresh.button(t('Refresh map','नक्सा अद्यावधिक गर्नुहोस्'))
    with closing(database(demo)) as db:
        if demo and reset.button(t('Clear practice reports','अभ्यास रिपोर्ट हटाउनुहोस्')):
            with db:db.execute('DELETE FROM reports')
        rows=groups(db)
    c1,c2,c3=st.columns(3)
    c1.metric(t('Reports','रिपोर्ट'),sum(r[2] for r in rows))
    c2.metric(t('Municipalities','नगरपालिका'),len(set(r[0] for r in rows)))
    c3.metric(t('Groups with 3+ reports','३ वा बढी रिपोर्ट भएका समूह'),sum(r[2]>=3 for r in rows))
    if not rows:st.info(t('Submit a leaf report to place the first marker.','पहिलो चिन्ह राख्न पातको रिपोर्ट पठाउनुहोस्।'))
    else:
        for loc,j,count,_ in rows:
            if count>=3:st.warning(f'{loc} · {crop(CROPS[j])} · {name(j)} · {count} — '+t('Review suggested','समीक्षा आवश्यक'))
        points=[dict(lat=places[x][0],lon=places[x][1],radius=170+60*sum(r[2] for r in rows if r[0]==x)) for x in sorted(set(r[0] for r in rows))]
        st.map(pd.DataFrame(points),size='radius',color='#187452',zoom=10 if len(points)==1 else None,height=310)
        st.caption(t('Approximate municipality centres. Map tiles need internet. The review threshold of 3 is illustrative.','नगरपालिकाका अनुमानित केन्द्र। नक्साका लागि इन्टरनेट चाहिन्छ। ३ रिपोर्टको सीमा उदाहरण मात्र हो।'))
        st.dataframe(pd.DataFrame([[x,crop(CROPS[j]),name(j),n,datetime.fromtimestamp(ts,timezone(timedelta(hours=5,minutes=45))).strftime('%d %b %H:%M')] for x,j,n,ts in rows],columns=[t('Place','स्थान'),t('Crop','बाली'),t('Possible match','सम्भावित नतिजा'),t('Count','सङ्ख्या'),t('Latest (NPT)','समय')]),hide_index=True)
st.divider()
st.caption('KrishiRakshak  /  '+t('Prototype • Not validated on Nepali farms','नमुना प्रणाली • नेपालका खेतमा परीक्षण बाँकी')+'  •  [Model](https://huggingface.co/imaflower/plantvillage-mobilenetv3)  ·  [PlantVillage](https://github.com/spMohanty/PlantVillage-Dataset)')
