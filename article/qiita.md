# ロンドンに落ちた爆弾はランダムか？ — 1946年の1ページ論文を地図と情報理論でやり直す

1944年、ロンドンには音もなく降ってくる兵器があった。弾道ミサイルV-2だ。超音速で落ちてくるため、爆発音が聞こえたときにはもう着弾している。警報も回避も意味がない。

![V-1の直撃を受けたCleverly Estate（1945年）](https://upload.wikimedia.org/wikipedia/commons/thumb/4/43/Cleverly_estate_after_a_direct_hit_from_a_V1_rocket%2C_1945_%286841305380%29.jpg/1280px-Cleverly_estate_after_a_direct_hit_from_a_V1_rocket%2C_1945_%286841305380%29.jpg)
<sub><sub>V兵器（V-1飛行爆弾）の直撃を受けた集合住宅 Cleverly Estate（ロンドン西部 Shepherd's Bush、1945年）。この一撃で住民30人が亡くなった。写真: © PeabodyLDN（[Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Cleverly_estate_after_a_direct_hit_from_a_V1_rocket,_1945_(6841305380).jpg), CC BY 2.0）</sub></sub>

1944年から45年にかけて、ロンドンにはV-1だけで2,300発以上（発射数は約1万発）、V-2も数百発が落ちた[^counts]。LCCの被害地図から復元された着弾点を、現代の地図に重ねてみる。

![ロンドンに落ちたV-1・V-2の着弾点地図](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/00_map/fig0_v1v2_map_landmarks.png?v=20261231a)
<sub><sub>**図⓪**: ロンドン・カウンティ議会（LCC）の爆撃被害地図から復元された着弾点[^data]。青がV-1（887件）、赤がV-2（119件）。タワーブリッジとビッグベンの写真は場所のイメージをつかむための目印であり、これらの建物に着弾したという意味ではない。写真: Tower Bridge © Diliff, Big Ben © Lisboaff（Wikimedia Commons, CC BY-SA 3.0）</sub></sub>

ロンドン市民の間ではこう噂された——「**狙われている地区がある**」。同じ場所の近くに何発も落ちるからだ。

例えばグリニッジ駅の周辺。駅をはさんだ半径300 mの円の中に、V-1が6発落ちている（LCC地図の162ページには、駅のすぐ脇に並んだ着弾が記録されている）。これを見れば「鉄道が狙われている」と考えるのが自然だろう。

![グリニッジ駅周辺のV-1着弾ズームアップ](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/00_map/fig0_cluster_zoom.png?v=20261231a)
<sub><sub>グリニッジ駅周辺のズームアップ。青がV-1着弾点。地図: © OpenStreetMap contributors (ODbL) / データ: Shaw & Shaw, Zenodo (CC-BY 4.0)</sub></sub>

一方で、そこから西へ4 kmほどのオールド・ケント・ロード周辺には、同じ縮尺で見ても半径500 mに1発も落ちていない場所がある。

![オールド・ケント・ロード周辺の空白地帯ズームアップ](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/00_map/fig0_empty_zoom.png?v=20261231a)
<sub><sub>同じ縮尺のズームアップ。この円の中にV-1の記録はない。地図: © OpenStreetMap contributors (ODbL) / データ: Shaw & Shaw, Zenodo (CC-BY 4.0)</sub></sub>

密に落ちた場所と、まったく落ちていない場所。この差は「狙い」なのか、それとも偶然でも起きることなのか。


この噂に統計で答えたのが、保険数理士のR. D. Clarkeだ。1946年、わずか1ページの論文で[^clarke]。

![Clarke (1946) "An Application of the Poisson Distribution" 全文](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/clarke1946_paper.png?v=20261231a)
<sub><sub>Clarke (1946) "An Application of the Poisson Distribution", *Journal of the Institute of Actuaries*, 72, 481。本文・数式・結果の表まで含めてこれで全部である。</sub></sub>

彼の結論は、**狙い撃ち（クラスター）仮説を支持する根拠はない**、というものだった。


## この記事でやること

1. Clarkeが何を・どうやって確かめたのかを、実データで再現する
2. 同じデータを、現代の道具（KDE＋相互情報量）でもう一度検定する

結論を先に言うと——**答えは同じにならない。そしてそれはどちらかが間違っているからではない**。

## ① Clarke (1946) の再現: 「爆弾はポアソン分布に従う」

Clarkeのアイデアは驚くほどシンプルだ——**ランダムなら着弾点はポアソン分布に従う。では、実データではどうなっているのだろうか？** なお、Clarkeが検定したのはV-2ではなく、数の多いV-1飛行爆弾のほうである[^v1v2]。

#### ランダムなら、ポアソン分布に従う

「完全にランダム」とは、どの場所も等しく落ちやすく、互いに独立に落ちるということ（空間統計でいう一様ポアソン点過程）。このとき、領域をマス目に切って数えると、マスごとのヒット数はポアソン分布——「一定区間あたりの稀な事象の回数」が従う、統計学の教科書の定番の分布[^textbook]——に従う。つまりランダムである限り、「k発落ちたマスがいくつあるはずか」が理論値として計算できる。

ここで注意したいのは、**ランダム＝均等ではない**ということだ。試しに、本当にランダムに532発ばらまくシミュレーションを2回やってみる。

![一様ランダムに532発ばらまいたシミュレーション2回](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/fig1_grid_counts.png?v=20261231a)
<sub><sub>**図①-1**: どちらも一様ランダムに532発をばらまいたもの。</sub></sub>

どちらも完全にランダムなのに、「濃いマスの連なり」や「空白地帯」が自然に生じているし、ムラの出方も毎回違う。冒頭で見たグリニッジの密集や空白地帯も、この範囲に収まっているかもしれない——それを目視ではなく統計で確かめるのが、ポアソン分布との照合だ。

#### 実データで確かめる

原論文には地図が1枚もない（場所は「南ロンドン」としか書かれていない）。なので、まず検定対象の領域を地図で見てみよう。Shaw & Shaw (2019)[^shaw] が公開した座標データを使う。Clarkeは南ロンドンから144 km²の領域を選んだ[^aoi]。

![V-1・V-2着弾点とClarke流の検定領域](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/00_map/fig0_v1v2_map_aoi.png?v=20261231a)
<sub><sub>**図①-2**: 冒頭の地図に検定領域（破線）を重ねたもの。この矩形の中をさらに拡大して、検定対象のV-1を見る。</sub></sub>

この領域を0.5 km四方のマス目576個に切る。

![検定領域を576マスに分割](https://qiita-image-store.s3.ap-northeast-1.amazonaws.com/0/4050635/b1cacf30-702b-4720-880d-433896b8234e.png)
<sub><sub>**図①-3**: 144 km²を0.5 km四方の576マスに分割。赤が検定対象の532発。</sub></sub>

そして、各マスに落ちたV-1の数を数える。

![マスごとのヒット数](https://qiita-image-store.s3.ap-northeast-1.amazonaws.com/0/4050635/a9b21427-f229-42cd-aa32-fedb7c317f7b.png)
<sub><sub>**図①-4**: マスごとのヒット数（0のマスは塗りなし）。</sub></sub>

#### ポアソン分布と比べる

532発を576マスで割ると、1マスあたり平均 λ = 532/576 ≈ 0.92発。ランダムなら、ヒット数の度数分布は Poisson(0.92) に従うはずだ。実測と理論値を比べる。

![観測度数とポアソン期待値の比較](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/01_clarke/fig1_poisson.png?v=20261231a)
<sub><sub>**図①-5**: 観測度数とポアソン期待値。χ² = 6.20（自由度4）。Clarkeの度数からの再計算（p = 0.88[^chisq]）もShawらの再現（p = 0.18）も同じ結論で、本記事の計算はShawらと一致した。</sub></sub>

χ²検定の結果は **p = 0.18**。有意水準5%を大きく上回り、**統計的には「ポアソン分布に従っている」と言えそうだ**（正確には「従っていないとは言えない」）。

ここまでが1946年の答えである。度数の上では狙い撃ちの証拠はなく、**「同じ地区に何発も落ちる」ことは、ランダムでも普通に起きる**、ということである。

## ② では、マス目の「並び」まで見たら？ — 相互情報量による検証

Clarkeの方法には一つの死角がある。**マス目の度数分布は「どのマスがどこにあるか」を捨てている**。極端な話、ヒット数の多いマスが全部領域の東側に固まっていても、度数分布さえ同じなら検定結果は変わらない[^chi2sens]。

「極端な話」では済まさずに、実際に作って確かめてみよう。実測のマスごと度数（0が237マス、1が189マス、…、5が1マス）を**多重集合としてそのまま保ったまま**、ヒット数の多いマスを東の列から順に詰め直した「反例データ」を構成する。度数分布が同一なので、χ²は定義上まったく同じ値（p = 0.18）を返す。

![度数分布が同一で配置だけ異なる反例](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/02_mi/fig2_adversarial.png?v=20261231a)
<sub><sub>**図②-0**: 上が実測、下が同じ度数を東に寄せた反例。χ²（度数）はどちらも p = 0.18 で区別できないが、位置を見るJSDは反例を p < 0.0001 で棄却する（B = 10,000、構成と検定のコードは `article/02_mi/adversarial.py`。実測のJSD p値が後述の0.0025とわずかに違うのは独立のモンテカルロ実行による誤差）。</sub></sub>

これほど露骨に偏っていてもχ²の値は1ビットも動かない——「度数分布は並びを捨てている」とはこういう意味だ。

そこで、位置情報を保持したまま検定してみる。

- 実測の着弾点からカーネル密度推定（KDE、バンド幅500 m）で「滑らかな密度の地図」を作る
- 「完全ランダムなら期待される密度の地図」との乖離を**ジェンセン・シャノン・ダイバージェンス（JSD）**で測る。JSDは「空間位置」×「実測か理論か」という2変数の**相互情報量**に一致する[^jsdmi]
- その乖離が偶然の範囲か、モンテカルロ・シミュレーション10,000回で判定する

![実測KDE密度と帰無密度の比較](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/02_mi/fig2_kde_maps.png?v=20261231a)
<sub><sub>**図②-1**: 実測のKDE密度（上）と一様帰無の期待密度（中）。下段は後述する大域トレンド成分。</sub></sub>

![帰無分布と観測統計量](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/02_mi/fig2_null_dist.png?v=20261231a)
<sub><sub>**図②-2**: シミュレーション10,000回の帰無分布と実測値。</sub></sub>

結果は **p = 0.0025**。χ²では「ランダムと区別がつかない」（p = 0.18）のに、位置まで見ると**一様ランダムでは説明できない偏りが検出される**。

この結果はバンド幅の選び方に依存しない（250 m〜2,000 mの4水準すべてで p < 0.05）[^sens]。

ただし、これは「狙い撃ちのクラスターを見つけた」という意味ではない。密度地図（図②-1下段）を見ると、検出されたのは領域内の**ゆるやかな密度の勾配**だ。Clarkeは「密度がほぼ一定」になるよう領域を選んだと書いているが、532発の実データで見ると、矩形の中ですら密度は一定ではなかった。

実際、この大域的な勾配を帰無仮説に組み込む（勾配どおりの非一様ランダムと比較する）と、p = 0.42 となり、**勾配を除いた後に残る「狙い撃ち的な局所クラスター」の証拠はない**。

逆に言えば、χ²という手法自体が悪いわけでもない。同じ532発を「列ごとの合計」で集計し直してχ²にかけると、東西方向の偏りは p = 0.008 でちゃんと検出できる（南北方向は p = 0.15 で検出されない）。**捨てていたのは手法ではなく、集計の設計だった**。

![列・行の周辺和に対するχ²検定](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/02_mi/fig2_marginals.png?v=20261231a)
<sub><sub>**図②-3**: 同じマス目集計を、列（東西36本）と行（南北16本）の合計に潰してそれぞれ一様性のχ²検定にかけたもの。東西方向だけが棄却され、JSDが検出した勾配の向きと一致する。</sub></sub>

図①-5と同じ流儀で、この周辺和の度数分布をポアソン期待値と見比べることもできる。列の合計はランダムならPoisson(λ=532/36≈14.8)、行の合計はPoisson(λ=532/16≈33.3)に従うはずだ。

![列合計の度数分布とポアソン期待値](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/02_mi/fig2_marginal_poisson_cols.png?v=20261231a)
<sub><sub>**図②-4**: 列合計（東西方向36本）の度数分布。25発・27発といった裾の列がポアソン期待からはみ出しており、散らばりが大きい（分散指数1.66）。</sub></sub>

![行合計の度数分布とポアソン期待値](https://raw.githubusercontent.com/Druk-Drink/london-v1-kde-mi/main/article/02_mi/fig2_marginal_poisson_rows.png?v=20261231a)
<sub><sub>**図②-5**: 行合計（南北方向16本）の度数分布。本数が16本と少ないため凸凹してはいるが、ポアソン期待とおおむね整合する（分散指数1.37、χ² p = 0.15）。</sub></sub>

マス単位（図①-5）では分散指数0.999と完璧にポアソン的だったのに、**東西方向に束ねた途端に過分散（1.66）が現れる**。緩やかな勾配は、細かく切ると各マスの期待値の差として薄まって見えなくなるが、勾配の向きに沿って束ねると分散として浮かび上がる——集計の設計がすべて、ということがここからも見える。

つまり:

- **χ²（度数）**は、マスの並びを捨てるため、度数分布に表れにくい緩やかな配置の偏りを見逃すことがある。今回のケースAではそれが起きた
- **KDE+JSD（位置）**は、その緩やかな偏り（一次の密度勾配）に最も敏感
- 2つの検定は「どちらが正しい」ではなく、**ランダムさの別の側面を見ている**

「ランダムか？」という問いは、実は1つの問いではなかった——これが本記事の答えである。

## まとめ

| 問い | 手法 | 答え |
|---|---|---|
| マスごとの度数はランダムと整合するか | χ²（Clarke 1946） | 整合する（p = 0.18） |
| 空間配置まで一様ランダムと整合するか | KDE + JSD（相互情報量） | 一様ではない（p = 0.0025）。ただし緩やかな密度勾配であり、狙い撃ちのクラスターの証拠ではない（勾配込みの帰無では p = 0.42） |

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
[^v1v2]: Clarke (1946) の原文は「flying-bomb attack」とだけ書いており、扱ったのはV-1の537発のみ。V-2（rocket）への言及は一度もない。V-2が「ランダムの恐怖」の象徴として語り継がれているのは、ピンチョンの小説『重力の虹』がClarkeのポアソン分布の逸話をV-2に重ねて描いたためで、Shaw & Shaw (2019) はこの取り違えを指摘した上で、V-2にClarke流の検定を初めて適用した（2025年の訂正版で「V-2はポアソン分布を棄却、p = 0.0077」）。V-2の統計的検証は少数データ（64発）の扱いが絡むため、本記事の続編で扱う。
[^data]: LCC爆撃被害地図（190ページのA3資料）から[Shaw兄弟が手動で座標化したもの](https://www.google.com/maps/d/viewer?mid=1VwyxV_e_LAwzbyJPCAF-C7aCRVNA5W7N&ll=51.509018493447314%2C-0.05324588962980492&z=14)。地図は建物被害の記録が基礎のため、公園・水面などへの着弾は記録が薄い可能性がある点は留意。
[^aoi]: Clarkeは領域の場所を「南ロンドン」としか書いておらず、座標は不明（当時は機密情報だった可能性がある）。ただし選定基準は書かれており、「基本確率（密度）がほぼ一定とみなせる領域」を選んだとしている。Shawらの再検証も同じ基準で代表的な144 km²の矩形を南ロンドンから選んでおり、本記事はそのShawらの矩形（補足解析に座標が明記されている）をそのまま使った。
[^textbook]: 定番の解説としては東京大学出版会『統計学入門（基礎統計学I）』など。https://www.utp.or.jp/book/b300857.html （書影の転載は出版社の許諾が必要なため、リンクのみとする）
[^shaw]: Shaw & Shaw (2019)。Clarkeの537発に対し本記事の矩形内は532発。ShawらはLCC地図がClarkeの使った領域全体を含まないと考え、同じ基準で自分たちの矩形を選び直しているため、両者は同一の領域とは限らない。
[^chisq]: Clarke自身の論文はχ² = 1.17（自由度4）を報告しており、p値の記載はない。p = 0.88はその再計算値。本記事のχ²は6区分（0〜4, 5以上）・λ推定込みの自由度4で計算した。教科書的には期待度数が5未満の区分（5以上: 期待1.51）は併合するが、ここでは先行研究の再現を優先した。4以上を併合してもp = 0.105で結論は変わらない。
[^chi2sens]: ただしχ²が配置に完全に盲目というわけではない。偏りが強く、マス度数の分散を膨らませる（過分散になる）レベルであればχ²も検出する。実際、ShawらはLCC全域（南部に強く偏る）に対してはχ²でp = 4.8×10⁻⁶と棄却している。見逃すのは「度数分布にほとんど表れない程度の緩やかな偏り」である。
[^sens]: 感度分析の詳細・乱数シード・全結果は `article/02_mi/results.json` にある（B=10,000、seed固定で再現可能）。なおマス度数の分散指数は0.999でほぼ完全にポアソン的であり、χ²が検出できなかったのは当然といえる。一方で東西4分割の度数は[118, 136, 180, 98]（χ² p = 4.5×10⁻⁶）で、位置を使えば単純な方法でも勾配は見える。
[^jsdmi]: 正確には、実測と理論を等確率（各1/2）で混合したときの相互情報量I(位置; 区分)がJSDに一致する。また測っているのはKDEで平滑化しグリッド化した後の分布間の乖離であり、点過程そのものの情報量ではない。
