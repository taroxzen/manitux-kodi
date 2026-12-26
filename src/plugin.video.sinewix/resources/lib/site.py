from __future__ import absolute_import, unicode_literals
import json
import re
from html import unescape
import manituxhttp
try:
    from urllib.parse import parse_qs, quote, urlencode, urljoin, urlparse
except ImportError:
    from urllib import quote, urlencode
    from urlparse import parse_qs, urljoin, urlparse
I = bytes.fromhex('68747470733a2f2f796466766664697a6970616e656c2e72752f7075626c69632f617069').decode('utf-8')
l = bytes.fromhex('3969514e4335485177506c6146754a446b686e634a3558544a38666547584f4a61744141').decode('utf-8')
II = [{bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('6c61746573742d736572696573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('736572696573').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('44697a69207c20536f6e2044697a696c6572').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f67656e7265732f6c61746573747365726965732f616c6c2f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 12}, {bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('6c61746573742d6d6f76696573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('6d6f766965').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('46696c6d207c20536f6e2046696c6d6c6572').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f67656e7265732f6c61746573746d6f766965732f616c6c2f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 12}, {bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('6c61746573742d616e696d6573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('616e696d65').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('416e696d65207c20536f6e20416e696d656c6572').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f67656e7265732f6c6174657374616e696d65732f616c6c2f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 12}, {bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('6c61746573742d657069736f646573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('736572696573').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('44697a69207c20536f6e2042c3b66cc3bc6d6c6572').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f6d656469612f736572696573457069736f646573416c6c2f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 15, bytes.fromhex('657069736f646573').decode('utf-8'): True}, {bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('6372696d652d736572696573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('736572696573').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('44697a692054c3bc72207c205375c3a7').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f67656e7265732f6d656469614c6962726172792f73686f772f38302f73657269652f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 12}, {bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('6372696d652d6d6f76696573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('6d6f766965').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('46696c6d2054c3bc72207c205375c3a7').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f67656e7265732f6d656469614c6962726172792f73686f772f38302f6d6f7669652f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 12}, {bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('6d7973746572792d736572696573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('736572696573').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('44697a692054c3bc72207c2047697a656d').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f67656e7265732f6d656469614c6962726172792f73686f772f393634382f73657269652f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 12}, {bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('6d7973746572792d6d6f76696573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('6d6f766965').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('46696c6d2054c3bc72207c2047697a656d').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f67656e7265732f6d656469614c6962726172792f73686f772f393634382f6d6f7669652f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 12}, {bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('616e696d6174696f6e2d6d6f76696573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('6d6f766965').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('46696c6d2054c3bc72207c20416e696d6173796f6e').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f67656e7265732f6d656469614c6962726172792f73686f772f31362f6d6f7669652f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 12}, {bytes.fromhex('6964').decode('utf-8'): bytes.fromhex('7761722d736572696573').decode('utf-8'), bytes.fromhex('74797065').decode('utf-8'): bytes.fromhex('736572696573').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'): bytes.fromhex('44697a692054c3bc72207c2053617661c59f').decode('utf-8'), bytes.fromhex('70617468').decode('utf-8'): bytes.fromhex('2f67656e7265732f6d656469614c6962726172792f73686f772f31303736392f73657269652f7b6b65797d').decode('utf-8'), bytes.fromhex('7065725f70616765').decode('utf-8'): 12}]

class SineWixSite(object):
    CLIENT_IDENTIFIERS = (bytes.fromhex('6368726f6d655f313434').decode('utf-8'), bytes.fromhex('636c6f756473637261706572').decode('utf-8'))
    SIGNATURE = bytes.fromhex('3330383230353838333038323033373061303033303230313032303231343562626662626139373931646237353861643132323935363336653039346162346230376463323433303064303630393261383634383836663730643031303130623035303033303734333130623330303930363033353530343036313330323535353333313133333031313036303335353034303831333061343336313663363936363666373236653639363133313136333031343036303335353034303731333064346436663735366537343631363936653230353636393635373733313134333031323036303335353034306131333062343736663666363736633635323034393665363332653331313033303065303630333535303430623133303734313665363437323666363936343331313033303065303630333535303430333133303734313665363437323666363936343330323031373064333233313331333233313335333233323330333433333333356131383066333233303335333133313332333133353332333233303334333333333561333037343331306233303039303630333535303430363133303235353533333131333330313130363033353530343038313330613433363136633639363636663732366536393631333131363330313430363033353530343037313330643464366637353665373436313639366532303536363936353737333131343330313230363033353530343061313330623437366636663637366336353230343936653633326533313130333030653036303335353034306231333037343136653634373236663639363433313130333030653036303335353034303331333037343136653634373236663639363433303832303232323330306430363039326138363438383666373064303130313031303530303033383230323066303033303832303230613032383230323031303061353130366132346262336639633061616633613262323238663739346235656166313735376261373538623139373336613339643162646337336663393833613732333762386435636135313536636661393939633164616233343138626263326265303932306530656530303163386161343831326431646165373564303830663039653931653061626461383366663961373665383338346134343239663438343932343830363961353935303562313261633263313462613265346431613133616663646166353465353038363937666639323861396637333865366634613666633237343039633535333239656231343962356666383963356132643763303662663965363230383666393535636164313764376265323632336565396435656335363036386561646332336362303936356131336666393764343966653130656634316166633665656361333662346163653935383230393766616666383966353930626338333163646233613639656563356431356236376333663263616434396533376564303533373333653364326434303063343737353562393332626462653135643734396664366164316463653330626135653636303934646662366565366636346361666238303765313162313961393930633564303738633664363730316364613062646562323165393934303466663136363037346634633839623034633431386634653739343064623563373836343763343735626366623835643463346538333665653764376331643533653965373336623564393664346234643862393832303930363462373239616336613638326435356136613933306535313864383439383938626232383332396361306161613133336235653532373061396435393430636163366166343830326135376664393731656664613931616262363032383832646436616136636532623233366235376235326565323438313439386630636163626363326333366332333862633834626563616437656161663131323562396131636139646564366337396633663238336135323035303337373830396232613939393564363665313633366230656434323666646438363835633437636231386538323037376634616566636330373838376531646335386234643634626531363332663065376234363235646136663430633635613835313261363435346134623936393633653766383736313336653663303036396135313961373961643633323037386564393635616131323438323435383036306330333065643530646237303664383534663838636230303436333062343932383564386166386234373166663866363037303638373832363431323238376235303034396263623764316236623632656639303230333031303030316133313033303065333030633036303335353164313330343035333030333031303166663330306430363039326138363438383666373064303130313062303530303033383230323031303035316330623762643739333138316463323963613737376433373733663932386133363663383436396563663266613363666230373665383833313937306431396262326239366534346538636363363437636630363936626238323461633631633233643935383532356432383363616232363033376230346435386161373962663932313932646238343361646635633236613938306630383164326630653134663735396663356666346335626233646365303836303239396266653762333439613831353561326566616637333162613235636537393661383063313434326337626638306638633161373931326666306236663635393232363433313533333732353161383436343630313934666135393466383166333866396535323333613633323031653933316164396361623562663131396632343032353631336633303731393465616136656233396138336633633035613439626133343435356231616666376336383339626262363537643933393266666466333937343332616636653536626139353334613862303764373036306665303936393163366366303763623533323466363762336363303837316138633632316438316665373164373130383563353532303661346635376532356637373466643462393739623239396538626230373662353066636134326661353764613264353139666433356134613763303133376261626165643433343566383033316236336236613731663565383236386637303964363538636364376332613538383439333739643235626661353938633366346132633364396237643839323835666566656237663065633635313337643338623038636534333261313536383862363234613137396536613461353035656263336263646662633464343333303530386565326438643066303136393234646365633231613638333865663764383334633666343362646534613532303165643062336262346539626433373762343730653336626366356263336435363136396462643865333935363761613764636534643161386138613534613565316161366662316138616162303036323636396139363666393665313563636365366665313265613565366138623863383832336264633934393838636133393735396664316363386664386165356333643734646235306231373463663764373736353530313663303735633931643433396564303163633061396636393563393966616433623534393566623663623165303161356661303230636336303232613835633037656335356639656261383937313966383665343964333461623562643230386335663730636365643262376237393633633031346638343034343332393739623530366465323965').decode('utf-8')

    def __init__(IIIll, user_agent):
        IIIll.user_agent = user_agent
        IIIll.session = manituxhttp.Session(client_identifier=IIIll.CLIENT_IDENTIFIERS[0])
        IIIll.page_cache = {}

    def categories(IIIll):
        return [{bytes.fromhex('7469746c65').decode('utf-8'): item[bytes.fromhex('7469746c65').decode('utf-8')], bytes.fromhex('75726c').decode('utf-8'): IIIll.internal(bytes.fromhex('636174616c6f67').decode('utf-8'), id=item[bytes.fromhex('6964').decode('utf-8')])} for item in II]

    def get_page_items(IIIll, III, page_number=1):
        action, IllI = IIIll.parse_internal(III)
        catalog = IIIll.catalog(IllI.get(bytes.fromhex('6964').decode('utf-8')))
        if action != bytes.fromhex('636174616c6f67').decode('utf-8') or not catalog:
            return []
        page_number = max(1, int(page_number))
        llII = IIIll.api_get(catalog[bytes.fromhex('70617468').decode('utf-8')].format(key=l), {bytes.fromhex('70616765').decode('utf-8'): page_number})
        items = IIIll.data_list(llII)
        IIIll.page_cache[III, page_number] = len(items)
        if catalog.get(bytes.fromhex('657069736f646573').decode('utf-8')):
            return [IIIll.episode_item(item, catalog[bytes.fromhex('74797065').decode('utf-8')]) for item in IIIll.unique_items(items)]
        return [IIIll.content_item(item, catalog[bytes.fromhex('74797065').decode('utf-8')]) for item in items]

    def has_next_page(IIIll, III, page_number):
        action, IllI = IIIll.parse_internal(III)
        catalog = IIIll.catalog(IllI.get(bytes.fromhex('6964').decode('utf-8'))) if action == bytes.fromhex('636174616c6f67').decode('utf-8') else None
        lII = IIIll.page_cache.get((III, int(page_number)), 0)
        return bool(catalog and lII >= int(catalog.get(bytes.fromhex('7065725f70616765').decode('utf-8')) or 12))

    def search(IIIll, query):
        query = (query or bytes.fromhex('').decode('utf-8')).strip()
        if not query:
            return []
        llII = IIIll.api_get(bytes.fromhex('2f7365617263682f7b307d2f7b317d').decode('utf-8').format(quote(query), l), timeout=18)
        IIIII = llII.get(bytes.fromhex('736561726368').decode('utf-8')) if isinstance(llII, dict) else []
        items = []
        for item in IIIII or []:
            Ill = IIIll.item_type(item)
            lI = IIIll.content_item(item, Ill)
            if lI.get(bytes.fromhex('7469746c65').decode('utf-8')):
                lI[bytes.fromhex('7469746c65').decode('utf-8')] = bytes.fromhex('5b7b307d5d207b317d').decode('utf-8').format(IIIll.type_title(Ill), lI[bytes.fromhex('7469746c65').decode('utf-8')])
            items.append(lI)
        return items

    def detail(IIIll, video):
        action, IllI = IIIll.parse_internal(video.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
        if action == bytes.fromhex('706c6179').decode('utf-8'):
            return IIIll.episode_detail(video)
        Ill = IllI.get(bytes.fromhex('74797065').decode('utf-8')) or video.get(bytes.fromhex('636f6e74656e745f74797065').decode('utf-8')) or bytes.fromhex('6d6f766965').decode('utf-8')
        content_id = IllI.get(bytes.fromhex('6964').decode('utf-8')) or video.get(bytes.fromhex('6964').decode('utf-8'))
        lIl = IIIll.content_detail(Ill, content_id)
        if not lIl:
            return video
        detail = IIIll.content_item(lIl, Ill)
        detail.update({bytes.fromhex('706c6f74').decode('utf-8'): lIl.get(bytes.fromhex('6f76657276696577').decode('utf-8')) or video.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('6475726174696f6e').decode('utf-8'): IIIll.duration(lIl), bytes.fromhex('74616773').decode('utf-8'): IIIll.genre_line(lIl), bytes.fromhex('736f7572636573').decode('utf-8'): []})
        if Ill == bytes.fromhex('6d6f766965').decode('utf-8'):
            detail[bytes.fromhex('736f7572636573').decode('utf-8')] = IIIll.source_items(lIl.get(bytes.fromhex('766964656f73').decode('utf-8')), detail)
        else:
            detail[bytes.fromhex('657069736f646573').decode('utf-8')] = IIIll.series_episodes(Ill, content_id, detail, lIl)
        return detail

    def episode_detail(IIIll, episode):
        if episode.get(bytes.fromhex('736f7572636573').decode('utf-8')):
            return episode
        action, IllI = IIIll.parse_internal(episode.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8')))
        Ill = IllI.get(bytes.fromhex('74797065').decode('utf-8')) or episode.get(bytes.fromhex('7365726965735f74797065').decode('utf-8')) or bytes.fromhex('736572696573').decode('utf-8')
        content_id = IllI.get(bytes.fromhex('6964').decode('utf-8')) or episode.get(bytes.fromhex('7365726965735f6964').decode('utf-8'))
        IIIIl = IllI.get(bytes.fromhex('736561736f6e').decode('utf-8')) or episode.get(bytes.fromhex('736561736f6e').decode('utf-8'))
        lll = IllI.get(bytes.fromhex('657069736f6465').decode('utf-8')) or episode.get(bytes.fromhex('657069736f6465').decode('utf-8'))
        lIl = IIIll.content_detail(Ill, content_id)
        IIlll = IIIll.find_episode(lIl, IIIIl, lll)
        item = IIIll.episode_item(IIlll or episode, Ill, content_id, episode.get(bytes.fromhex('706172656e74').decode('utf-8')) or {}, IIIIl)
        item[bytes.fromhex('736f7572636573').decode('utf-8')] = IIIll.source_items((IIlll or {}).get(bytes.fromhex('766964656f73').decode('utf-8')), item)
        if not item[bytes.fromhex('736f7572636573').decode('utf-8')]:
            item[bytes.fromhex('736f7572636573').decode('utf-8')] = [{bytes.fromhex('6c6162656c').decode('utf-8'): bytes.fromhex('4f796e6174').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): episode.get(bytes.fromhex('75726c').decode('utf-8'), bytes.fromhex('').decode('utf-8'))}]
        return item

    def resolve_source(IIIll, IIlIl):
        action, IllI = IIIll.parse_internal(IIlIl)
        if action == bytes.fromhex('706c6179').decode('utf-8') and IllI.get(bytes.fromhex('73747265616d').decode('utf-8')):
            return (IIIll.resolve_stream_url(IllI.get(bytes.fromhex('73747265616d').decode('utf-8')) or bytes.fromhex('').decode('utf-8')), [])
        return (IIIll.resolve_stream_url(IIlIl or bytes.fromhex('').decode('utf-8')), [])

    def resolve_stream_url(IIIll, IIllI):
        if bytes.fromhex('6d65646961666972652e636f6d2f66696c652f').decode('utf-8') in (IIllI or bytes.fromhex('').decode('utf-8')):
            return IIIll.resolve_mediafire(IIllI)
        return IIllI

    def resolve_mediafire(IIIll, url):
        page = IIIll.get_text(url, {bytes.fromhex('416363657074').decode('utf-8'): bytes.fromhex('746578742f68746d6c2c6170706c69636174696f6e2f7868746d6c2b786d6c2c6170706c69636174696f6e2f786d6c3b713d302e392c2a2f2a3b713d302e38').decode('utf-8'), bytes.fromhex('557365722d4167656e74').decode('utf-8'): IIIll.user_agent}, timeout=20)
        lIll = (bytes.fromhex('69643d5b225c275d646f776e6c6f6164427574746f6e5b225c275d5b5e3e5d2b687265663d5b225c275d285b5e225c275d2b295b225c275d').decode('utf-8'), bytes.fromhex('687265663d5b225c275d285b5e225c275d2b295b225c275d5b5e3e5d2b69643d5b225c275d646f776e6c6f6164427574746f6e5b225c275d').decode('utf-8'), bytes.fromhex('617269612d6c6162656c3d5b225c275d446f776e6c6f61642066696c655b225c275d5b5e3e5d2b687265663d5b225c275d285b5e225c275d2b295b225c275d').decode('utf-8'))
        for lIlI in lIll:
            IlIl = re.search(lIlI, page or bytes.fromhex('').decode('utf-8'), re.I)
            if IlIl:
                Il = urljoin(url, unescape(IlIl.group(1)))
                if not IIIll.is_mediafire_file_page(Il):
                    return Il
        return bytes.fromhex('').decode('utf-8')

    def content_detail(IIIll, Ill, content_id):
        if not content_id:
            return {}
        if Ill == bytes.fromhex('6d6f766965').decode('utf-8'):
            llII = IIIll.api_get(bytes.fromhex('2f6d656469612f64657461696c2f7b307d2f7b317d').decode('utf-8').format(quote(str(content_id), safe=bytes.fromhex('').decode('utf-8')), l), timeout=18)
        else:
            llII = IIIll.api_get(bytes.fromhex('2f7365726965732f73686f772f7b307d2f7b317d').decode('utf-8').format(quote(str(content_id), safe=bytes.fromhex('').decode('utf-8')), l), timeout=18)
        return llII if isinstance(llII, dict) else {}

    def series_episodes(IIIll, Ill, content_id, Illl, lIl):
        episodes = []
        for season in sorted(lIl.get(bytes.fromhex('736561736f6e73').decode('utf-8')) or [], key=lambda item: IIIll.safe_int(item.get(bytes.fromhex('736561736f6e5f6e756d626572').decode('utf-8')))):
            IIIIl = season.get(bytes.fromhex('736561736f6e5f6e756d626572').decode('utf-8'))
            for episode in sorted(season.get(bytes.fromhex('657069736f646573').decode('utf-8')) or [], key=lambda item: IIIll.safe_int(item.get(bytes.fromhex('657069736f64655f6e756d626572').decode('utf-8')))):
                episodes.append(IIIll.episode_item(episode, Ill, content_id, Illl, IIIIl))
        return episodes

    def source_items(IIIll, videos, Illl):
        sources = []
        for IIll, video in enumerate(videos or [], 1):
            stream = IIIll.safe_url(video.get(bytes.fromhex('6c696e6b').decode('utf-8')) or video.get(bytes.fromhex('75726c').decode('utf-8')) or bytes.fromhex('').decode('utf-8'))
            if not stream:
                continue
            label = IIIll.source_label(video, Illl, IIll)
            sources.append({bytes.fromhex('6c6162656c').decode('utf-8'): label, bytes.fromhex('75726c').decode('utf-8'): IIIll.internal(bytes.fromhex('706c6179').decode('utf-8'), stream=stream), bytes.fromhex('73747265616d').decode('utf-8'): stream, bytes.fromhex('7469746c65').decode('utf-8'): Illl.get(bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('696d616765').decode('utf-8'): Illl.get(bytes.fromhex('696d616765').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('706c6f74').decode('utf-8'): Illl.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8'))})
        return sources

    def api_get(IIIll, path, IllI=None, timeout=25):
        query = urlencode({key: IlIII for key, IlIII in (IllI or {}).items() if IlIII not in (None, bytes.fromhex('').decode('utf-8'))})
        url = I + path + (bytes.fromhex('3f').decode('utf-8') + query if query else bytes.fromhex('').decode('utf-8'))
        text = IIIll._get_text(url, timeout)
        return json.loads(text)

    def _get_text(IIIll, url, timeout):
        return IIIll.get_text(url, IIIll.headers(), timeout)

    def get_text(IIIll, url, headers, timeout=25):
        IlII = None
        for IIlI in IIIll.CLIENT_IDENTIFIERS:
            if IIIll.session.client_identifier != IIlI:
                IIIll.session = manituxhttp.Session(client_identifier=IIlI)
            try:
                lllI = IIIll.session.get(url, headers=headers, timeout=timeout, allow_redirects=True, tls_client_identifier=IIlI)
                if lllI.status_code in (401, 403, 429) and IIlI != IIIll.CLIENT_IDENTIFIERS[-1]:
                    IlII = manituxhttp.HTTPError(lllI)
                    continue
                lllI.raise_for_status()
                return lllI.text
            except (manituxhttp.HTTPError, manituxhttp.RequestError) as exc:
                IlII = exc
                if IIlI == IIIll.CLIENT_IDENTIFIERS[-1]:
                    raise
        raise IlII

    def headers(IIIll):
        return {bytes.fromhex('416363657074').decode('utf-8'): bytes.fromhex('6170706c69636174696f6e2f6a736f6e').decode('utf-8'), bytes.fromhex('43616368652d436f6e74726f6c').decode('utf-8'): bytes.fromhex('6d61782d6167653d30').decode('utf-8'), bytes.fromhex('436f6e6e656374696f6e').decode('utf-8'): bytes.fromhex('4b6565702d416c697665').decode('utf-8'), bytes.fromhex('68617368323536').decode('utf-8'): bytes.fromhex('37313162666634616665623437663037616230386130623037653835643338333565373339323935653861363336316462373765656264393364393633303662').decode('utf-8'), bytes.fromhex('7369676e6174757265').decode('utf-8'): IIIll.SIGNATURE, bytes.fromhex('557365722d4167656e74').decode('utf-8'): IIIll.user_agent}

    def content_item(IIIll, item, Ill):
        title = IIIll.title(item)
        content_id = IIIll.content_id(item)
        llIl = IIIll.safe_url(item.get(bytes.fromhex('706f737465725f70617468').decode('utf-8')))
        backdrop = IIIll.safe_url(item.get(bytes.fromhex('6261636b64726f705f706174685f7476').decode('utf-8')) or item.get(bytes.fromhex('6261636b64726f705f70617468').decode('utf-8'))) or llIl
        return {bytes.fromhex('7469746c65').decode('utf-8'): title, bytes.fromhex('75726c').decode('utf-8'): IIIll.internal(bytes.fromhex('64657461696c').decode('utf-8'), type=Ill, id=content_id), bytes.fromhex('6964').decode('utf-8'): content_id, bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'): Ill, bytes.fromhex('696d616765').decode('utf-8'): llIl, bytes.fromhex('6261636b64726f70').decode('utf-8'): backdrop, bytes.fromhex('706c6f74').decode('utf-8'): item.get(bytes.fromhex('6f76657276696577').decode('utf-8')) or bytes.fromhex('').decode('utf-8'), bytes.fromhex('79656172').decode('utf-8'): IIIll.year(item), bytes.fromhex('726174696e67').decode('utf-8'): IIIll.rating(item), bytes.fromhex('74616773').decode('utf-8'): IIIll.genre_line(item)}

    def episode_item(IIIll, item, Ill, IIlII=None, Illl=None, season=None):
        Illl = Illl or {}
        IIIIl = item.get(bytes.fromhex('736561736f6e5f6e756d626572').decode('utf-8')) or season
        lll = item.get(bytes.fromhex('657069736f64655f6e756d626572').decode('utf-8'))
        IlI = bytes.fromhex('').decode('utf-8')
        if IIIIl and lll:
            IlI = bytes.fromhex('537b303a3032647d457b313a3032647d').decode('utf-8').format(IIIll.safe_int(IIIIl), IIIll.safe_int(lll))
        title = bytes.fromhex('202d20').decode('utf-8').join([lIIl for lIIl in (IlI, item.get(bytes.fromhex('6e616d65').decode('utf-8')) or bytes.fromhex('').decode('utf-8')) if lIIl])
        image = IIIll.safe_url(item.get(bytes.fromhex('7374696c6c5f70617468').decode('utf-8'))) or Illl.get(bytes.fromhex('696d616765').decode('utf-8'), bytes.fromhex('').decode('utf-8'))
        llll = {bytes.fromhex('7469746c65').decode('utf-8'): title or bytes.fromhex('42c3b66cc3bc6d').decode('utf-8'), bytes.fromhex('75726c').decode('utf-8'): IIIll.internal(bytes.fromhex('706c6179').decode('utf-8'), type=Ill, id=IIlII or item.get(bytes.fromhex('6964').decode('utf-8')), season=IIIIl, episode=lll), bytes.fromhex('636f6e74656e745f74797065').decode('utf-8'): bytes.fromhex('657069736f6465').decode('utf-8'), bytes.fromhex('7365726965735f74797065').decode('utf-8'): Ill, bytes.fromhex('7365726965735f6964').decode('utf-8'): IIlII or item.get(bytes.fromhex('6964').decode('utf-8')), bytes.fromhex('736561736f6e').decode('utf-8'): IIIIl, bytes.fromhex('657069736f6465').decode('utf-8'): lll, bytes.fromhex('696d616765').decode('utf-8'): image, bytes.fromhex('6261636b64726f70').decode('utf-8'): Illl.get(bytes.fromhex('6261636b64726f70').decode('utf-8')) or image, bytes.fromhex('706c6f74').decode('utf-8'): item.get(bytes.fromhex('6f76657276696577').decode('utf-8')) or Illl.get(bytes.fromhex('706c6f74').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('79656172').decode('utf-8'): IIIll.year(item) or Illl.get(bytes.fromhex('79656172').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('726174696e67').decode('utf-8'): IIIll.rating(item) or Illl.get(bytes.fromhex('726174696e67').decode('utf-8'), bytes.fromhex('').decode('utf-8')), bytes.fromhex('706172656e74').decode('utf-8'): Illl}
        llll[bytes.fromhex('736f7572636573').decode('utf-8')] = IIIll.source_items(item.get(bytes.fromhex('766964656f73').decode('utf-8')), llll)
        return llll

    def internal(IIIll, action, **IllI):
        IIl = {key: IlIII for key, IlIII in IllI.items() if IlIII not in (None, bytes.fromhex('').decode('utf-8'))}
        query = urlencode(IIl)
        return bytes.fromhex('73696e657769783a2f2f7b307d7b317d').decode('utf-8').format(action, bytes.fromhex('3f').decode('utf-8') + query if query else bytes.fromhex('').decode('utf-8'))

    def parse_internal(IIIll, url):
        lIII = urlparse(url or bytes.fromhex('').decode('utf-8'))
        if lIII.scheme != bytes.fromhex('73696e65776978').decode('utf-8'):
            return (bytes.fromhex('706c6179').decode('utf-8'), {bytes.fromhex('73747265616d').decode('utf-8'): url})
        action = lIII.netloc or lIII.path.strip(bytes.fromhex('2f').decode('utf-8')) or bytes.fromhex('636174616c6f67').decode('utf-8')
        IllI = {key: IlIIl[0] for key, IlIIl in parse_qs(lIII.query).items()}
        return (action, IllI)

    @staticmethod
    def catalog(ll):
        for catalog in II:
            if catalog[bytes.fromhex('6964').decode('utf-8')] == ll:
                return catalog
        return None

    @staticmethod
    def data_list(llII):
        if not isinstance(llII, dict):
            return []
        lIl = llII.get(bytes.fromhex('64617461').decode('utf-8'))
        return lIl if isinstance(lIl, list) else []

    @staticmethod
    def unique_items(items):
        IIIlI = set()
        llll = []
        for item in items or []:
            key = item.get(bytes.fromhex('6964').decode('utf-8')) or item.get(bytes.fromhex('6e616d65').decode('utf-8')) or json.dumps(item, sort_keys=True)
            if key in IIIlI:
                continue
            IIIlI.add(key)
            llll.append(item)
        return llll

    @staticmethod
    def find_episode(lIl, IIIIl, lll):
        for season in lIl.get(bytes.fromhex('736561736f6e73').decode('utf-8')) or []:
            if str(season.get(bytes.fromhex('736561736f6e5f6e756d626572').decode('utf-8'))) != str(IIIIl):
                continue
            for episode in season.get(bytes.fromhex('657069736f646573').decode('utf-8')) or []:
                if str(episode.get(bytes.fromhex('657069736f64655f6e756d626572').decode('utf-8'))) == str(lll):
                    return episode
        return {}

    @staticmethod
    def item_type(item):
        IlIII = (item.get(bytes.fromhex('74797065').decode('utf-8')) or bytes.fromhex('').decode('utf-8')).lower()
        if IlIII == bytes.fromhex('6d6f766965').decode('utf-8'):
            return bytes.fromhex('6d6f766965').decode('utf-8')
        if IlIII == bytes.fromhex('616e696d65').decode('utf-8'):
            return bytes.fromhex('616e696d65').decode('utf-8')
        return bytes.fromhex('736572696573').decode('utf-8')

    @staticmethod
    def source_label(video, Illl, IIll):
        label = video.get(bytes.fromhex('6c616e67').decode('utf-8')) or video.get(bytes.fromhex('6e616d65').decode('utf-8')) or bytes.fromhex('4b61796e616b207b307d').decode('utf-8').format(IIll)
        if str(label).strip().casefold() == bytes.fromhex('7475726b697368').decode('utf-8'):
            return bytes.fromhex('4f796e6174').decode('utf-8')
        return label

    @staticmethod
    def type_title(Ill):
        return {bytes.fromhex('6d6f766965').decode('utf-8'): bytes.fromhex('46696c6d').decode('utf-8'), bytes.fromhex('616e696d65').decode('utf-8'): bytes.fromhex('416e696d65').decode('utf-8'), bytes.fromhex('736572696573').decode('utf-8'): bytes.fromhex('44697a69').decode('utf-8')}.get(Ill, bytes.fromhex('566964656f').decode('utf-8'))

    @staticmethod
    def safe_url(url):
        if not url:
            return bytes.fromhex('').decode('utf-8')
        return re.sub(bytes.fromhex('5e687474703a2f2f').decode('utf-8'), bytes.fromhex('68747470733a2f2f').decode('utf-8'), str(url))

    @staticmethod
    def is_mediafire_file_page(url):
        lIII = urlparse(url or bytes.fromhex('').decode('utf-8'))
        return bytes.fromhex('6d65646961666972652e636f6d').decode('utf-8') in lIII.netloc and bytes.fromhex('2f66696c652f').decode('utf-8') in lIII.path

    @staticmethod
    def safe_int(IlIII, llI=0):
        try:
            return int(IlIII)
        except Exception:
            return llI

    @staticmethod
    def title(item):
        for key in (bytes.fromhex('6e616d65').decode('utf-8'), bytes.fromhex('7469746c65').decode('utf-8'), bytes.fromhex('6f726967696e616c5f6e616d65').decode('utf-8'), bytes.fromhex('6f726967696e616c5f7469746c65').decode('utf-8')):
            if item.get(key):
                return re.sub(bytes.fromhex('5c732b').decode('utf-8'), bytes.fromhex('20').decode('utf-8'), str(item.get(key))).strip()
        return bytes.fromhex('').decode('utf-8')

    @staticmethod
    def content_id(item):
        for key in (bytes.fromhex('6964').decode('utf-8'), bytes.fromhex('6d656469615f6964').decode('utf-8'), bytes.fromhex('7365726965735f6964').decode('utf-8')):
            if item.get(key):
                return str(item.get(key))
        return bytes.fromhex('').decode('utf-8')

    @staticmethod
    def year(item):
        IlIII = item.get(bytes.fromhex('72656c656173655f64617465').decode('utf-8')) or item.get(bytes.fromhex('66697273745f6169725f64617465').decode('utf-8')) or item.get(bytes.fromhex('6169725f64617465').decode('utf-8')) or bytes.fromhex('').decode('utf-8')
        IlIl = re.search(bytes.fromhex('5c622831397c3230295c647b327d5c62').decode('utf-8'), str(IlIII))
        return IlIl.group(0) if IlIl else bytes.fromhex('').decode('utf-8')

    @staticmethod
    def rating(item):
        try:
            IlIII = float(item.get(bytes.fromhex('766f74655f61766572616765').decode('utf-8')))
        except Exception:
            return bytes.fromhex('').decode('utf-8')
        return bytes.fromhex('7b303a2e31667d').decode('utf-8').format(IlIII) if IlIII > 0 else bytes.fromhex('').decode('utf-8')

    @staticmethod
    def duration(item):
        try:
            return str(int(item.get(bytes.fromhex('72756e74696d65').decode('utf-8')))) if item.get(bytes.fromhex('72756e74696d65').decode('utf-8')) else bytes.fromhex('').decode('utf-8')
        except Exception:
            return bytes.fromhex('').decode('utf-8')

    @staticmethod
    def genre_line(item):
        IlIII = item.get(bytes.fromhex('67656e72655f6e616d65').decode('utf-8')) or item.get(bytes.fromhex('67656e7265736e616d65').decode('utf-8'))
        if isinstance(IlIII, list):
            return bytes.fromhex('2c20').decode('utf-8').join([str(lIIl) for lIIl in IlIII if lIIl])
        if isinstance(IlIII, str):
            return IlIII
        IIIl = []
        for IIII in item.get(bytes.fromhex('67656e726573').decode('utf-8')) or []:
            if isinstance(IIII, dict) and IIII.get(bytes.fromhex('6e616d65').decode('utf-8')):
                IIIl.append(IIII.get(bytes.fromhex('6e616d65').decode('utf-8')))
            elif isinstance(IIII, str):
                IIIl.append(IIII)
        return bytes.fromhex('2c20').decode('utf-8').join(IIIl)
