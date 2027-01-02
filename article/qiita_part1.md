# ロンドンに落ちた爆弾はランダムか？ — 1946年の1ページ論文を地図でやり直す

1944年、ロンドンには音もなく降ってくる兵器があった。弾道ミサイルV-2だ。超音速で落ちてくるため、爆発音が聞こえたときにはもう着弾している。警報も回避も意味がない。

![発射されるV-2ロケット（ペーネミュンデ、1943年）](https://upload.wikimedia.org/wikipedia/commons/3/3c/Bundesarchiv_Bild_141-1880%2C_Peenem%C3%BCnde%2C_Start_einer_V2.jpg)
<sub><sub>1943年夏、ドイツ・ペーネミュンデの試験場から発射されるV-2（発射約4秒後）。写真: Bundesarchiv, Bild 141-1880 / [CC BY-SA 3.0 DE](https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_141-1880,_Peenem%C3%BCnde,_Start_einer_V2.jpg)（ドイツ連邦公文書館 / Wikimedia Commons）</sub></sub>

![V-1の直撃を受けたCleverly Estate（1945年）](https://upload.wikimedia.org/wikipedia/commons/thumb/4/43/Cleverly_estate_after_a_direct_hit_from_a_V1_rocket%2C_1945_%286841305380%29.jpg/1280px-Cleverly_estate_after_a_direct_hit_from_a_V1_rocket%2C_1945_%286841305380%29.jpg)
<sub><sub>V兵器（V-1飛行爆弾）の直撃を受けた集合住宅 Cleverly Estate（ロンドン西部 Shepherd's Bush、1945年）。この一撃で住民30人が亡くなった。写真: © PeabodyLDN（[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Cleverly_estate_after_a_direct_hit_from_a_V1_rocket,_1945_(6841305380).jpg), CC BY 2.0）</sub></sub>

1944年から45年にかけて、ロンドンにはV-1だけで2,300発以上（発射数は約1万発）、V-2も数百発が落ちた[^counts]。被害地図から復元された着弾点を、現代の地図に重ねてみる。

![ロンドンに落ちたV-1・V-2の着弾点地図](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/00_map/fig0_v1v2_map_landmarks.png?v=20270102e)
<sub><sub>**図⓪**: ロンドン・カウンティ議会（LCC）の爆撃被害地図から復元された着弾点[^data]。青がV-1（887件）、赤がV-2（119件）。タワーブリッジとビッグベンの写真は場所のイメージをつかむための目印であり、これらの建物に着弾したという意味ではない。写真: Tower Bridge © Diliff, Big Ben © Lisboaff（Wikimedia Commons, CC BY-SA 3.0）</sub></sub>

ロンドン市民の間ではこう噂された——「**狙われている地区がある**」。同じ場所の近くに何発も落ちるからだ。

例えばグリニッジ駅の周辺。駅をはさんだ半径300 mの円の中に、V-1が6発落ちている。これを見れば「鉄道が狙われている」と考えるのが自然だろう。

![グリニッジ駅周辺のV-1着弾ズームアップ](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/00_map/fig0_cluster_zoom.png?v=20270102e)
<sub><sub>グリニッジ駅周辺のズームアップ。青がV-1着弾点。地図: © OpenStreetMap contributors (ODbL) / データ: Shaw & Shaw, Zenodo (CC-BY 4.0)</sub></sub>

一方で、そこから西へ4 kmほどのオールド・ケント・ロード周辺には、同じ縮尺で見ても半径500 mに1発も落ちていない場所がある。

![オールド・ケント・ロード周辺の空白地帯ズームアップ](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/00_map/fig0_empty_zoom.png?v=20270102e)
<sub><sub>同じ縮尺のズームアップ。この円の中にV-1の記録はない。地図: © OpenStreetMap contributors (ODbL) / データ: Shaw & Shaw, Zenodo (CC-BY 4.0)</sub></sub>

密に落ちた場所と、まったく落ちていない場所。この差は「狙い」なのか、それとも偶然でも起きることなのか。


この噂に統計で答えたのが、保険数理士のR. D. Clarkeだ。1946年、わずか1ページの論文で[^clarke]。

![Clarke (1946) "An Application of the Poisson Distribution" 全文](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/clarke1946_paper.png?v=20261231a)
<sub><sub>Clarke (1946) "An Application of the Poisson Distribution", *Journal of the Institute of Actuaries*, 72, 481。本文・数式・結果の表まで含めてこれで全部である。</sub></sub>

彼の結論は、**狙い撃ち（クラスター）仮説を支持する根拠はない**、というものだった。


## この記事でやること

Clarkeが何を・どうやって確かめたのかを、実データ・実座標で再現する。

## ① Clarke (1946) の再現: 「爆弾はポアソン分布に従う」

彼のアイデアはシンプルだった。**ランダムなら着弾点はポアソン分布に従う。では、観測データはポアソン分布に従うのか？** というものだ。なお、Clarkeが検定したのはV-2ではなく、数の多いV-1飛行爆弾のほうである[^v1v2]。

![発射台上のV-1飛行爆弾（1944年）](https://upload.wikimedia.org/wikipedia/commons/b/bf/Bundesarchiv_Bild_146-1975-117-26%2C_Marschflugk%C3%B6rper_V1_vor_Start.jpg)
<sub><sub>発射前のV-1飛行爆弾（Fieseler Fi 103、1944年）。パルスジェットエンジンと翼を持つ、今でいう巡航ミサイル。写真: Bundesarchiv, Bild 146-1975-117-26 / Lysiak / [CC BY-SA 3.0 DE](https://commons.wikimedia.org/wiki/File:Bundesarchiv_Bild_146-1975-117-26,_Marschflugk%C3%B6rper_V1_vor_Start.jpg)（ドイツ連邦公文書館 / Wikimedia Commons）</sub></sub>

#### ランダムなら、ポアソン分布に従う

V-1が「狙い」なしに落ちるとしよう。つまり、どの場所も等しく落ちやすく、互いに独立に落ちる（空間統計でいう一様ポアソン点過程）。このとき着弾はどんな姿になるだろうか。直感的には「だいたい均等にばらける」ように思える。試しに、10×10＝100マスに100発（1マスあたり平均1発）をランダムにばらまいてみると——

![100マスに100発を一様ランダムにばらまくシミュレーション10回](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/fig1_grid_counts.png?v=20270102c)
<sub><sub>**図①-1**: すべて一様ランダム。本記事ではランダム（シミュレーション）は赤系、実測データは青系で示す。</sub></sub>

均等にはならない。どの回にも「濃いマスの連なり」や「空白地帯」が自然に生じ、出方も毎回違う。**ランダム＝均等ではない**のだ。

では無秩序かというと、そうでもない。各回の度数分布（k発のマスがいくつあるか）を重ねると、**どれも同じ形——ポアソン分布——のまわりに散らばっている**。

![10回の度数分布とポアソン分布](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/fig1_sim_poisson.png?v=20270102a)
<sub><sub>**図①-2**: 薄い線が図①-1の各回の度数分布、濃い破線がポアソン分布 Poisson(λ=1)×100マス。λは1マスあたりの平均発数（100発÷100マス=1）。</sub></sub>

ちなみに、この「ランダムの斑」は、均等な配置とも、狙い撃ちが作る斑とも、度数分布の形がはっきり違う。

![規則的・ランダム・クラスターの比較](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/fig1_three_patterns.png?v=20270102a)
<sub><sub>**図①-3**: 同じ100発・同じ100マスでも、メカニズムが違えば度数分布の形が変わる。均等配置は k=1 に集中（分散/平均 ≈ 0）、ランダムはポアソンに一致（≈ 1）、クラスターは「0発のマス」と「高カウントのマス」が両方過剰（≫ 1）。</sub></sub>

クラスター（狙い撃ち）があると、空のマスと高カウントのマスが両方増える——Clarkeが度数分布を見張った理由がこれだ。

ランダムは均等ではないが、ばらつき方には法則がある——これが「ランダムなら着弾点はポアソン分布に従う」の意味だ。だからこそ、グリニッジの密集や空白地帯がランダムが生むムラの範囲で説明がつくのか——**ランダムでは説明できないほどのズレがあるか**——を、ポアソン分布との照合で確かめられる。

#### 実データで確かめる

原論文には地図が1枚もない（場所は「南ロンドン」としか書かれていない）。なので、まず検定対象の領域を地図で見てみよう。Shaw & Shaw (2019)[^shaw] が公開した座標データを使う。Clarkeは南ロンドンから144 km²の領域を選んだ[^aoi]。

![V-1・V-2着弾点とClarke流の検定領域](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/00_map/fig0_v1v2_map_aoi.png?v=20261231a)
<sub><sub>**図①-4**: 冒頭の地図に検定領域（破線）を重ねたもの。この矩形の中をさらに拡大して、検定対象のV-1を見る。</sub></sub>

この領域を0.5 km四方のマス目576個に切る。

![検定領域を576マスに分割](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/fig1_aoi_map.png?v=20270102f)
<sub><sub>**図①-5**: 144 km²を0.5 km四方の576マスに分割。濃い青が検定対象の532発、薄い青は領域外のV-1。</sub></sub>

そして、各マスに落ちたV-1の数を数える。

![マスごとのヒット数](https://qiita-image-store.s3.ap-northeast-1.amazonaws.com/0/4050635/a9b21427-f229-42cd-aa32-fedb7c317f7b.png)
<sub><sub>**図①-6**: マスごとのヒット数（0のマスは塗りなし）。</sub></sub>

数えた結果を度数分布（0発のマスが何個、1発のマスが何個、…）にまとめると、こうなる。

![観測された度数分布](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/fig1_freq_obs.png?v=20270102b)
<sub><sub>**図①-7**: マスごとのヒット数の度数分布。</sub></sub>

#### ポアソン分布と比べる

532発を576マスで割ると、1マスあたり平均 λ = 532/576 ≈ 0.92発。ランダムなら、ヒット数の度数分布はポアソン分布[^textbook] Poisson(0.92) に従い、「k発落ちたマスがいくつあるはずか」が理論値として計算できる。実測と比べる。

![観測度数とポアソン期待値の比較](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/fig1_poisson.png?v=20270102c)
<sub><sub>**図①-8**: 観測度数とポアソン期待値を重ねたもの。</sub></sub>

#### ポアソン分布と比べる（厳密に）

目で見る限り、棒と点はよく一致している。この「一致の度合い」を数値にするのが**χ²（カイ二乗）検定**だ。やることは単純で、区分ごとに「観測と期待のズレ」を

$$\frac{(観測 - 期待)^2}{期待}$$

として計算し、全区分で足し合わせる（以下、観測マス数をO、期待マス数をEと書く）。ズレが大きい区分ほど大きな値を足すので、合計（χ²値）が大きいほど「理論と合っていない」ことになる。

| ヒット数 k | 🟥 期待マス数 E<br>（ランダムなら） | 🟦 観測マス数 O<br>（実測） | (O−E)²/E |
|---:|---:|---:|---:|
| 0 | 228.72 | 237 | 0.30 |
| 1 | 211.25 | 189 | 2.34 |
| 2 | 97.56 | 115 | 3.12 |
| 3 | 30.03 | 28 | 0.14 |
| 4 | 6.94 | 6 | 0.13 |
| 5以上 | 1.51 | 1 | 0.17 |
| **合計** | 576 | 576 | **χ² = 6.20** |

最大の寄与でも3.12（k=2のマスが期待より17個ほど多い）で、突出した区分はない。このχ² = 6.20が「ランダムでも偶然出る範囲」かどうかは、χ²分布（自由度4[^chisq]）と照らして判定できる。

![χ²分布（自由度4）と観測値の位置](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/fig1_chi2_dist.png?v=20270102b)
<sub><sub>**図①-9**: ランダムならχ²値が従う分布（自由度4）。赤線が今回の観測値6.20で、それ以上の値が出る確率（青い面積）がp値。</sub></sub>

観測値6.20より大きなズレは、ランダムでも18%の確率で偶然起きる——つまり **p = 0.18** で、有意水準5%を大きく上回る。**統計的には「ポアソン分布に従っている」と言えそうだ**（正確には「従っていないとは言えない」）。Clarkeの度数からの再計算（p = 0.88[^chisq]）もShawらの再現（p = 0.18）も同じ結論で、本記事の計算はShawらと一致した。

ここまでが1946年の答えである。度数の上では狙い撃ちの証拠はなく、**「同じ地区に何発も落ちる」ことは、ランダムでも普通に起きる**、ということである。

——ただし、この話には続きがある。Clarkeの方法（マス目の度数分布）には一つの死角があり、同じデータを現代の道具で見直すと、答えは変わる。それは[続編](https://qiita.com/LocationTech/private/4b8f942dc17514b74435)で扱う。

コードとデータはGitHubで公開している: https://github.com/Druk-Drink/london-v1-kde-mi

## エピローグ

ロンドンに落ちたV-2の技術は、戦後そのまま米ソの宇宙開発の土台になった。帝国戦争博物館（IWM）はこう記している。

> The scientists and engineers responsible for V2 went on to play key roles in the post-war space programmes of the United States and Soviet Union. In particular, the V2's chief designer was rocket scientist Wernher von Braun, who would go on to design rockets for the United States military. [...] In 1969, a rocket designed by von Braun carried American astronauts to the Moon.
>
> <sub><sub>— Imperial War Museums, "[The V weapons](https://www.iwm.org.uk/history/second-world-war/bombing/v-weapons)"</sub></sub>

そして1946年——Clarkeがポアソン分布の論文を書いたその年に、ホワイトサンズで打ち上げられたV-2（13号機）が、人類初の宇宙からの地球の写真を撮っている。

![宇宙から撮影された最初の地球の写真（V-2、1946年）](https://qiita-image-store.s3.ap-northeast-1.amazonaws.com/0/4050635/b816e6ad-276c-480a-bb2e-881a35be5f6c.jpeg)
<sub><sub>**図③**: 1946年10月24日、V-2搭載カメラによる宇宙からの最初の地球写真。U.S. Army / White Sands Missile Range–Applied Physics Laboratory（[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:First_photo_from_space.jpg)、パブリックドメイン）</sub></sub>

## 出典・ライセンス

- 着弾点データ: Shaw, L. P. & Shaw, L. F. "V1 and V2 impact sites in London", Zenodo. doi:[10.5281/zenodo.14882695](https://doi.org/10.5281/zenodo.14882695), **CC-BY 4.0**
  - `V1-impacts.csv` — V-1着弾点887件（lon/lat および British National Grid easting/northing）
  - `V2-impacts.csv` — V-2着弾点119件（同上）
  - `supplementary.html` — 原著者による補足解析（R）。①の矩形領域の定義（easting 525000–543000, northing 172000–180000, 500 mグリッド）はここから取得
- 背景地図: © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright)。記事用に彩度を落とす加工をしている
- Clarke, R. D. (1946) "An Application of the Poisson Distribution", *Journal of the Institute of Actuaries*, 72, 481
- Shaw, L. P. & Shaw, L. F. (2019) "The flying bomb and the actuary", *Significance*, 16(5), 12–17（2025年3月訂正版）

[^counts]: V-1の数字はShaw & Shaw (2019)より（「9か月間で2,300発以上の飛行爆弾がロンドンに落ち、推定5,500人が死亡」）。発射数約1万発は帝国戦争博物館（IWM）「The V weapons」より。本記事の地図に出てくるのはこのうちLCC（ロンドン・カウンティ）境界内で記録された887発（V-1）と119発（V-2）。
[^clarke]: Clarke, R. D. (1946)。本文は実質1ページ＋表1つ。保険会社Prudentialの数理士だが、Shawらによれば、この論文は彼が戦時中に航空機生産省のためにV-1の分布を分析した軍事情報業務を、暗に示したものだという。
[^v1v2]: Clarke (1946) の原文は「flying-bomb attack」とだけ書いており、扱ったのはV-1の537発のみ。V-2（rocket）への言及は一度もない。V-2が「ランダムの恐怖」の象徴として語り継がれているのは、ピンチョンの小説『重力の虹』がClarkeのポアソン分布の逸話をV-2に重ねて描いたためで、Shaw & Shaw (2019) はこの取り違えを指摘した上で、V-2にClarke流の検定を初めて適用した（2025年の訂正版で「V-2はポアソン分布を棄却、p = 0.0077」）。
[^data]: LCC爆撃被害地図（190ページのA3資料）から[Shaw兄弟が手動で座標化したもの](https://www.google.com/maps/d/viewer?mid=1VwyxV_e_LAwzbyJPCAF-C7aCRVNA5W7N&ll=51.509018493447314%2C-0.05324588962980492&z=14)。地図は建物被害の記録が基礎のため、公園・水面などへの着弾は記録が薄い可能性がある点は留意。
[^aoi]: Clarkeは領域の場所を「南ロンドン」としか書いておらず、座標は不明（当時は機密情報だった可能性がある）。ただし選定基準は書かれており、「基本確率（密度）がほぼ一定とみなせる領域」を選んだとしている。Shawらの再検証も同じ基準で代表的な144 km²の矩形を南ロンドンから選んでおり、本記事はそのShawらの矩形（補足解析に座標が明記されている）をそのまま使った。
[^textbook]: 定番の解説としては東京大学出版会『統計学入門（基礎統計学I）』など。https://www.utp.or.jp/book/b300857.html （書影の転載は出版社の許諾が必要なため、リンクのみとする）
[^shaw]: Shaw & Shaw (2019)。Clarkeの537発に対し本記事の矩形内は532発。ShawらはLCC地図がClarkeの使った領域全体を含まないと考え、同じ基準で自分たちの矩形を選び直しているため、両者は同一の領域とは限らない。
[^chisq]: Clarke自身の論文はχ² = 1.17（自由度4）を報告しており、p値の記載はない。p = 0.88はその再計算値。本記事のχ²は6区分（0〜4, 5以上）・λ推定込みの自由度4で計算した。教科書的には期待度数が5未満の区分（5以上: 期待1.51）は併合するが、ここでは先行研究の再現を優先した。4以上を併合してもp = 0.105で結論は変わらない。
