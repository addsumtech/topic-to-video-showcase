#!/usr/bin/env python3
"""Build index.html (English) and cn/index.html (Chinese) from FILMS below.

Run from anywhere: python3 tools/build.py. Every film listed must have films/<id>.mp4 and posters/<id>.jpg;
the build stops if one is missing, so a page never links a film that is not in the repo.
"""
import hashlib
import html
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = 'https://video.addsumtech.com'
REPO = 'https://github.com/addsumtech/topic-to-video'

FILMS = [
    # cat: 'explainer' | 'tutorial' | 'product'; how: 'director' | 'director3d' | 'director_rec' | 'remotion' | 'html';
    # lang of the film; en/zh title,
    # kind and note. Notes state only what the film shows. Within a category, newest work first.
    # voice: False for a film with no voice-over (type and music only); every other film is narrated (measured
    # 2026-11-24 by transcribing each film's audio). Shown as a tag on its card.
    dict(cat='explainer', how='director3d', id='costco-hundred-dollars', lang='zh',
         title=('Costco’s two dollars', '开市客的两块钱'),
         kind=('Explainer', '科普讲解'),
         note=('You spend a hundred dollars at Costco. How much does it keep? The film opens the annual report for fiscal 2026 '
               'and lays an average hundred dollars of sales out as a hundred paving slabs on a warehouse floor: 88.91 is the '
               'goods, 9.15 runs the shops, and 1.94 is left. How can that be enough? The answer is the card you show at the '
               'door: membership fees come to another 1.99 for every hundred dollars sold, half of the operating profit. The '
               'figures are taken or worked out from Costco’s annual report, and two of its pages are on screen. The '
               'warehouse is a model made in Blender, with made-up goods; the two photographs show the real store in Neihu, '
               'Taipei. Independent, not affiliated with Costco.',
               '在开市客花一百美元，它能赚多少？影片翻开它 2026 财年的年报，把平均每一百美元的销售额铺成仓库地上的一百块地砖：'
               '88.91 是货的成本，9.15 是开店的开销，剩下 1.94。只留这么一点怎么够？答案是你进门时亮的那张卡：'
               '摊到每一百美元的销售额上，会员费又是 1.99，相当于营业利润的一半。数字取自开市客的年报或由它算出，其中两页原文就在画面里。'
               '仓库是用 Blender 做的模型，里面的商品是虚构的；两张照片拍的是真实的台北内湖店。独立制作，与开市客无关。')),
    dict(cat='explainer', how='director', id='ai-adds-like-a-clock', lang='en',
         title=('The AI that adds like a clock', '像时钟一样做加法的 AI'),
         kind=('Explainer', '科普讲解'),
         note=('Ask Claude how it added 36 and 59 and it says it carried the one; its makers looked inside and saw something '
               'else. So the film opens an older AI, GPT-J, on a laptop. It answers 105, ten too many, but the next four '
               'numbers on its list end in 5 too: it had the last digit. Two researchers at MIT had found something like '
               'a clock inside it, a dial with ten hours where the numbers sit. The film puts that to the test: '
               'everything stored at the first number is taken out, only a copy of the dials goes in, and the dials are '
               'turned. The last digit followed in 472 of 500 tries, with scrambled dials in 25. The numbers on screen come '
               'from our own run of GPT-J and the two papers credited at the end. Independent, not affiliated with '
               'Anthropic.',
               '问 Claude 36 加 59 是怎么算的，它说自己进了一位；可开发它的人看进内部，看到的不是这样。于是影片在一台笔记本电脑上'
               '打开一个老一些的 AI：GPT-J。它答 105，多了 10，但它列表里接下来的四个数也都以 5 结尾：个位它是有的。'
               '麻省理工学院的两位研究者在它里面发现了类似时钟的东西：数字排在一个只有十个钟点的表盘上。影片动手验证：'
               '把它在第一个数上存的内容全部拿掉，只放进复制的表盘，再转动表盘。500 次里有 472 次，答案的个位跟着变；'
               '换成打乱的表盘，只有 25 次。画面里的数字来自我们自己运行 GPT-J 的结果，以及片尾注明的两篇论文。'
               '独立制作，与 Anthropic 无关。')),
    dict(cat='explainer', how='director3d', id='heartbeat-sound', lang='en',
         title=('What your heartbeat sound really is', '你的心跳声到底是什么声音'),
         kind=('Explainer', '科普讲解'),
         note=('In 1816 René Laennec rolled up some paper, held it to a young woman’s chest and heard a heart more clearly '
               'than he ever had. He thought the sound was muscle. The film rides through one heartbeat, slowed about a '
               'hundred times, to show what it is: blood that starts to run back, stopped short by the valves. On the left '
               'side that is first the mitral valve (lub), then the aortic (dub). The heart is a Blender scene built '
               'on the Human Reference Atlas model (CC BY 4.0, reworked for the film); the heart sounds are cut from a real '
               'recording.',
               '1816 年，雷奈克卷起几张纸，一头贴在一位年轻女子的胸口，听到了比以往都清楚的心跳。他以为那是肌肉的声音。'
               '影片把一次心跳放慢约一百倍，带你穿过心脏看它到底是什么：正要倒流的血被瓣膜猛地拦住；在左心，先是二尖瓣（“扑”），'
               '再是主动脉瓣（“通”）。心脏是在 Blender 里做的，以 Human Reference Atlas 的心脏模型为基础'
               '（CC BY 4.0，为本片修改过）；心跳声剪自一段真实录音。')),
    dict(cat='explainer', how='director', id='earth-interior', lang='zh',
         title=('How do we know what is inside the Earth?', '没人去过地心，我们怎么知道地球内部长什么样？'),
         kind=('Explainer', '科普讲解'),
         note=('The deepest hole ever drilled, on the Kola Peninsula, reached 12,262 m in 1989: less than two thousandths '
               'of the Earth’s 6,371 km radius. Earthquake waves go where no one can. S waves never arrive beyond about '
               '104° from a quake, so the outer core is liquid; P waves bend in the core and leave a ring between 104° '
               'and 140°; waves found inside that ring after the 1929 New Zealand earthquake led Inge Lehmann to the '
               'solid inner core in 1936. Every ray on screen is computed through a standard Earth model (PREM); the '
               'borehole cap, the seismograph and Lehmann’s 1932 portrait are real photographs.',
               '人类钻得最深的洞在科拉半岛，1989 年钻到 12262 米，还不到地球半径 6371 公里的千分之二。地震波能去人去不了的地方：'
               '离震中约 104° 以外收不到横波，说明外核是液体；纵波在地核里拐弯，在 104° 到 140° 之间留下一圈收不到纵波的环；'
               '1929 年新西兰大地震后，这个环里居然收到了波，莱曼在 1936 年由此推出了固态的内核。画面里每一条波的路线都是按'
               '标准地球模型（PREM）算出来的；钻孔井口、地震仪和莱曼 1932 年的照片都是真实照片。')),
    dict(cat='explainer', how='director3d', id='titanic-sinking', lang='en',
         title=('Why the Titanic took 2 hours 40 minutes to sink', '泰坦尼克号为什么用了 2 小时 40 分钟才沉没'),
         kind=('Explainer', '科普讲解'),
         note=('The iceberg opened only about 12 square feet, in places along 300 feet of her side, but six of her '
               'sixteen compartments, and the walls between them stopped at E or D deck. As the bow went down, the sea '
               'spilled over each wall into the next room, one after another: 2 hours 40 minutes from the collision at '
               '11:40 p.m. to 2:20 a.m. The ship is a Blender model built from the 1911 plans; every water level in her '
               'rooms follows the 1912 British inquiry.',
               '冰山撞出的破口加起来只有约 12 平方英尺，散布在船侧约 300 英尺的范围里，却打开了 16 个舱室中的 6 个，'
               '而舱室之间的隔墙只修到 E 层或 D 层甲板。船头越沉越低，海水一间接一间地漫过隔墙顶端，流进下一个舱室：'
               '从晚上 11:40 撞上冰山到凌晨 2:20 沉没，正是这 2 小时 40 分钟。船是依据 1911 年图纸在 Blender 里建的模型；'
               '每个舱室里的水位都依据 1912 年英国的调查报告。')),
    dict(cat='explainer', how='director', id='shenzhen-border-town', lang='zh',
         title=('How Shenzhen grew from a border town into a megacity', '深圳是怎么从边境小镇变成超大城市的'),
         kind=('Explainer', '科普讲解'),
         note=('310,000 people in 1979, 18.24 million by the end of 2025. The Shenzhen River and Hong Kong on its far bank, '
               'the 49 km special economic zone drawn along it in 1980, factories crossing the river, and China’s first '
               'land auction in 1987. Told with real material: Landsat satellite images from 1979 to 2025, a night '
               'photograph from the space station and photographs of the place, every number sourced.',
               '1979 年只有 31 万人，到 2025 年底住着 1824 万人。隔着深圳河的香港、1980 年沿河划出的 49 公里经济特区、'
               '过河的工厂，以及 1987 年新中国第一次土地拍卖。全片用真实材料讲述：1979 到 2025 年的 Landsat 卫星影像、'
               '国际空间站拍摄的夜景和当地的照片，每个数字都有出处。')),
    dict(cat='explainer', how='director3d', id='diamond-sparkle-3d', lang='zh',
         title=('Why a diamond sparkles', '钻石为什么会闪闪发光'),
         kind=('Explainer', '科普讲解'),
         note=('Light bends as it enters the stone, a critical angle of about 24° traps it, two reflections off the back '
               'facets send it out the top, and dispersion splits it into colour. Every stone is rendered in Blender; '
               'the coloured fire is real dispersion: the colour shots are each rendered three times, at diamond’s red, green '
               'and blue refractive indices.',
               '光进入钻石时拐弯，约 24° 的临界角把它困住，背面两次反射把它从顶面送回，色散再把它拆成彩色。每颗钻石都用 '
               'Blender 渲染；画面里的火彩是真实的色散：彩色镜头都按钻石对红、绿、蓝光的三个折射率各渲染一遍再合成。')),
    dict(cat='explainer', how='director', id='falling-cat', lang='zh',
         title=('Why a falling cat lands on its feet', '猫为什么总能四脚着地'),
         kind=('Explainer', '科普讲解'),
         note=('A cat has nothing to push against in the air, yet it turns over: it folds into two halves and twists them '
               'in turn, so its total rotation stays zero (the 1969 two-cylinder model). Drawn as a risograph print: spot inks, '
               'halftone and paper grain.',
               '猫在空中无处借力，却能翻过身来：它把身体折成前后两半，轮流收腿伸腿，总转动始终为零（1969 年的两节圆柱模型）。'
               '画面是孔版印刷（risograph）风格：专色油墨、网点和纸张纹理。')),
    dict(cat='explainer', how='director', id='sky-blue-sunset', lang='zh',
         title=('Why the sky is blue and sunsets are red', '天空为什么是蓝的，晚霞为什么是红的'),
         kind=('Explainer', '科普讲解'),
         note=('Rayleigh scattering sends short wavelengths across the whole sky, blue about six times more than red; why '
               'the sky is not violet; and why the long, slanting path of evening light leaves only orange and red. Every '
               'sky on screen is computed from the physics the film explains: Rayleigh scattering by wavelength (1/λ⁴) '
               'over the length of the air path.',
               '瑞利散射把短波长的光撒满整片天空，蓝光被散射的程度约是红光的六倍；天为什么不是紫色；傍晚的阳光斜穿过厚得多的'
               '大气，最后只剩下橙光和红光。画面里的每一片天空都按片中讲的物理算出来：按波长计算的瑞利散射（1/λ⁴），'
               '乘上阳光穿过的空气路径。')),
    dict(cat='explainer', how='director', id='camera-lens', lang='en',
         title=('How a lens makes a sharp image', '镜头怎样拍出清晰的照片'),
         kind=('Explainer', '科普讲解'),
         note=('One point of light, a pinhole, glass that slows one side of a beam, a cone of rays meeting again behind the '
               'lens, and why only one distance can be exactly sharp.',
               '从一个光点讲起：小孔成像、玻璃让光束一侧变慢而拐弯、一锥光线在镜头后重新会聚，以及为什么只有一个距离能完全清晰。')),
    dict(cat='explainer', how='director', id='qr-torn-corner', lang='zh',
         title=('Why a torn QR code still scans', '二维码撕掉一角为什么还能扫'),
         kind=('Explainer', '科普讲解'),
         note=('Codewords, Reed–Solomon error correction and the finder marks, shown on one real version-2 code built '
               'for the film. Every tear it shows, the one that still scans and the ones that do not, was checked with '
               'a real decoder.',
               '码字、里德-所罗门纠错和定位标记，全部演示在一张为本片真实生成的 2 版二维码上。片中每一种撕法，'
               '扫得出的和扫不出的，都用真实的解码器验证过。')),
    dict(cat='explainer', how='director3d', id='mri-explainer', lang='en',
         title=('How an MRI scanner makes a picture', 'MRI 是怎么拍出身体内部的'),
         kind=('Explainer', '科普讲解'),
         note=('No X-rays: up to 60% of you is water, each hydrogen proton is a tiny magnet wobbling about 64 million '
               'times a second at 1.5 tesla, a radio pulse at that pitch tips them over, and the echo they give back '
               'becomes the picture. Each row of a real brain slice sings its own pitch, and the chord is split back '
               'into rows to rebuild the slice. The scanner is rendered in Blender.',
               '没有 X 射线：人体最多六成是水，每个氢原子核都是一块小磁铁，在 1.5 特斯拉下每秒摆动约 6400 万次；'
               '同频的射频脉冲把它们推倒，它们回响的信号就变成了图像。一张真实脑切片的每一行唱出自己的音高，'
               '和弦再被拆回各行，重建出这张切片。扫描仪用 Blender 渲染。')),
    dict(cat='explainer', how='remotion', id='anc-headphones', lang='en',
         title=('How noise cancelling works', '主动降噪是怎么回事'),
         kind=('Explainer', '科普讲解'),
         note=('Sound as squeezed and stretched air, the flipped wave that cancels it, the two microphones in an '
               'earbud and the tiny window of time they have to work in.',
               '声音是被挤压又拉开的空气；反相的波把它抵消；耳机里的两只麦克风，以及它们只有极短的时间窗口。')),
    dict(cat='tutorial', how='director', id='claude-getting-started', lang='en',
         title=('Getting started with Claude and Claude Code', 'Claude 与 Claude Code 上手讲解'),
         kind=('Getting-started guide', '上手讲解'),
         note=('It opens on the copy-paste loop of coding with a chat, then shows the two ways to use Claude. The app: '
               'add files with the + button or by dragging them in, keep material and instructions in a Project, ask '
               'for a dashboard you can filter by month and get it as an Artifact beside the chat, search the web. '
               'Claude Code: it works inside your project, gathering context, acting and checking the result. Install '
               'it with one line, type claude, ask what the project does, have it fix a bug and approve the change, '
               'then three habits: a CLAUDE.md file, specific requests, and checking the work with plan mode, '
               'rewind and tests. The app screens and every terminal session are real, captured in a demo project. '
               'An independent explainer, not made by Anthropic.',
               '片子从用聊天写代码时「复制、粘贴、运行、报错」的循环讲起，再分别介绍 Claude 的两种用法。App：用 + 号或拖拽添加文件，'
               '把常用资料和指令放进 Project，让它做一个能按月份筛选的仪表盘，结果以 Artifact 的形式出现在对话旁边，还能联网搜索。'
               'Claude Code：它在你的项目里工作，收集上下文、动手、再检查结果。一行命令安装，输入 claude，先问它这个项目是做什么的，'
               '再让它修一个 bug、由你确认改动；最后是三个习惯：写 CLAUDE.md、把要求说具体、用计划模式、回退和测试检查它的工作。'
               '片中的 App 界面和每一段终端会话都是真实的，在一个演示项目里录制。这是一部独立制作的讲解片，并非 Anthropic 出品。')),
    dict(cat='tutorial', how='director_rec', id='numbers-chart-tutorial', lang='en',
         title=('Make a chart in Numbers', '在 Numbers 里做一张图表'),
         kind=('Software tutorial', '软件操作教程'),
         note=('Turn a table into a column chart in Apple Numbers: select the cells with the headings (click, then '
               'Shift-click), Chart, the first column chart, drag it beside the table, Format, a chart style, a title; '
               'then change one number and the chart grows with it. Every click and keystroke is recorded from the real '
               'Numbers app, driven step by step, then edited to the voice: each click lands on the word that names it, '
               'keycaps show Shift and Return, the clicks and keys are heard, and the subtitles sit on the sheet’s own '
               'empty canvas. It ends on the five steps. The café figures are demo data.',
               '在苹果 Numbers 里把一张表格做成柱状图：连同表头选中单元格（点一下，再按住 Shift 点一下），点「图表」，选第一个柱状图，'
               '把它拖到表格旁边，点「格式」，换图表样式，加标题；再改一个数字，图表跟着长高。片中每一次点击和每一个按键，'
               '都是在真实的 Numbers 里一步步操作并录下来的，再按旁白剪辑：每次点击落在说到它的那个词上，按键提示标出 Shift 和'
               '回车，点击和打字有声音，字幕放在表格自己的空白画布上。片尾列出五个步骤。咖啡馆的数字是示例数据。')),
    dict(cat='product', how='director', id='gemini-4-models', lang='en',
         title=('Gemini 4: which one is yours?', 'Gemini 4：哪一款适合你？'),
         kind=('Product explainer', '产品讲解片'),
         note=('A two-minute narrated product film about Google\'s Gemini 4 models, Carbon, Neon, Hydrogen and Live, '
               'told the way a first-time user needs it: why there are four, how they differ in strength and price, what the '
               'thinking dial inside each one does, and which job each is for. Every model card, price and setting is a real Google AI Studio screen captured on a free account, '
               'and Hydrogen answers a real prompt on screen at its real speed; every benchmark figure is Google\'s own, from its '
               'announcements and changelog as of 11 December 2026, and every line was fact-checked against those pages. No music under the voice. Independent explainer, not '
               'made by or affiliated with Google.',
               '一部两分钟的带旁白产品讲解片，讲 Google 的 Gemini 4 系列：Carbon、Neon、Hydrogen 和 Live。按第一次用的人需要的'
               '顺序讲：为什么有四款、它们在能力和价格上有何不同、每款里的思考档位起什么作用、各适合什么任务。片中每张模型卡、每个价格和设置都是在免费账户的 Google AI '
               'Studio 里截取的真实界面，Hydrogen 按真实速度回答了一个真实问题；所有跑分数字都来自 Google 截至 2026 年 12 月 11 日'
               '的发布文章和更新日志，每一句都对照这些页面核查过。旁白下不放音乐。独立讲解作品，非 Google 制作，与 Google 无关。')),
    dict(cat='product', how='director', id='grok-bot-promo-38s', lang='en', voice=False,
         title=('Grok Bot in 38 seconds', 'Grok Bot 38 秒宣传片'),
         kind=('Product promo', '产品宣传片'),
         note=('A 38-second promo told in type and music, with no voice-over, set in the app’s own paper-white world. '
               'The Bots leap out of the real roster screen, each gets its own screen on a cloud computer, the laptop lid '
               'shuts while the work keeps going, and the board deck comes back finished in the real 7:58 AM chat, '
               'waiting for your OK. The roster, chat and welcome screens are the official screenshots; the mail, '
               'calendar and receipts on the Bots’ screens are demo content. Independent, not affiliated with xAI.',
               '一部 38 秒宣传短片，只有文字和配乐，没有旁白，全片在应用自己的纸白色世界里展开。Bot 们从真实的成员列表里'
               '跳出来，每个 Bot 在云端电脑上有自己的屏幕；笔记本合上了，工作还在继续；做好的董事会演示稿回到真实的早上 '
               '7:58 聊天里，等你点头。成员列表、聊天和欢迎页是官方截图；Bot 屏幕上的邮件、日历和报销单是示例内容。'
               '独立作品，与 xAI 无关。')),
    dict(cat='product', how='director', id='meta-muse-promo-52s', lang='en', voice=False,
         title=('Meta Muse in 52 seconds', 'Meta Muse 52 秒宣传片'),
         kind=('Product promo', '产品宣传片'),
         note=('A 52-second promo told in type and music, with no voice-over, made from Meta\'s own published material: '
               'the launch post, the muse.ai pages and the official launch video. A request about school emails becomes a '
               'shopping list; the screen goes dark when the app closes and Muse\'s status keeps working; Meta\'s approval '
               'card asks before the order, and the tap on Allow turns the frame blue on the music\'s hit. Unofficial, '
               'not made by or affiliated with Meta.',
               '一部 52 秒宣传短片，只有文字和配乐，没有旁白，取材于 Meta 自己公开的材料：发布文章、muse.ai 页面和官方发布'
               '视频。一句关于学校邮件的请求变成一张购物清单；关掉 App 后画面变暗，Muse 的状态仍在工作；下单前 Meta 的确认卡'
               '先征求同意，点下 Allow 的一刻，画面随音乐的重拍变成蓝色。非官方作品，与 Meta 无关。')),
    # the id keeps its old "45s": the skill repo's README links to it
    dict(cat='product', how='director', id='slide-maker-promo-45s', lang='en', voice=False,
         title=('slide-maker in 46 seconds', 'slide-maker 46 秒宣传片'),
         kind=('Product promo', '产品宣传片'),
         note=('A 46-second promo told in type and music, with no voice-over, made from finished decks and real '
               'slide-maker 7 runs. The parts of real covers move; a request is typed in Claude Code beside the two files '
               'it names; the same words appear in four designs, and the one picked becomes eight pages. A fault its '
               'independent reader found is marked and corrected, a title is retyped in PowerPoint, and one more sentence '
               'closes the gates on slide 2. The deck is an editable PowerPoint.',
               '一部 46 秒宣传短片，只有文字和配乐，没有旁白，取材于 slide-maker 7 做好的 PPT 和真实运行。真实封面上的元素动'
               '起来；在 Claude Code 里打出请求，旁边是它提到的两个文件；同样的文字做成四种设计，选中的一种做完 8 页。独立读者'
               '找出的一处问题被圈出并改正，标题在 PowerPoint 里直接改，再说一句话，第 2 页的闸门就关上。做出来的是可编辑的 '
               'PowerPoint。')),
    dict(cat='product', how='director', id='excalidraw-promo-45s', lang='en', voice=False,
         title=('Excalidraw in 45 seconds', 'Excalidraw 45 秒宣传片'),
         kind=('Product promo', '产品宣传片'),
         note=('A 45-second promo told in type and music, with no voice-over. One diagram is drawn live in the real '
               'excalidraw.com editor: sketched shapes, arrows that follow a dragged box, a flowchart from the keyboard. '
               'The real npm component then draws two collaborators, the scene becomes its real AES-GCM ciphertext as '
               '"what the server stores", and the editor ends up inside a demo docs app. Unofficial, not affiliated '
               'with Excalidraw.',
               '一部 45 秒宣传短片，只有文字和配乐，没有旁白。一张图在真实的 excalidraw.com 编辑器里现场画出：手绘风格的'
               '图形、跟着被拖动方框走的箭头、用键盘画出的流程图。随后真实的 npm 组件画出两位协作者，整个场景变成它真实的 '
               'AES-GCM 密文，也就是"服务器存的东西"，最后编辑器嵌进一个示例文档应用里。非官方作品，与 Excalidraw 无关。')),
    dict(cat='product', how='director', id='workbuddy-promo-30s', lang='en', voice=False,
         title=('WorkBuddy in 30 seconds', 'WorkBuddy 30 秒宣传片'),
         kind=('Product promo', '产品宣传片'),
         note=('A 30-second promo told in type and music, with no voice-over. It stays inside WorkBuddy’s real desktop '
               'app, from its official screenshots, with a 3D model of the app’s own companion perched on the input box: '
               'one typed sentence comes back as finished files (a dashboard, a spreadsheet, a report), several tasks '
               'run at once, and a daily AI news briefing runs on a schedule. The task and files on screen are the docs’ '
               'own demo. Unofficial, not affiliated with Tencent.',
               '一部 30 秒宣传短片，只有文字和配乐，没有旁白。全片都在 WorkBuddy 真实的桌面端界面里（依据官方截图），'
               '应用自带的小助手做成 3D 模型，坐在输入框上：打出一句话，交回做好的文件——仪表盘、表格、报告；'
               '多个任务同时跑；每天定时生成 AI 新闻简报。屏幕上的任务和文件是官方文档自带的示例。非官方作品，与腾讯无关。')),
    dict(cat='product', how='director', id='workbuddy-promo', lang='en',
         title=('WorkBuddy launch film', 'WorkBuddy 发布短片'),
         kind=('Product launch', '产品发布'),
         note=('Tencent WorkBuddy’s desktop app, from its official screenshots: the underscore at the end of its '
               'wordmark becomes the film’s cursor, types one sentence, and the finished files come back — a '
               'spreadsheet, a report, a dashboard. Unofficial, not affiliated with Tencent.',
               '用官网截图展示腾讯 WorkBuddy 桌面端：字标末尾的下划线变成全片的光标，打出一句话任务，做好的文件随即交回——'
               '表格、报告、仪表盘。非官方作品，与腾讯无关。')),
    dict(cat='product', how='director', id='topic-to-video-promo', lang='en',
         title=('topic-to-video launch film', 'topic-to-video 发布短片'),
         kind=('Launch film', '发布短片'),
         note=('The skill’s own launch film. It plays real clips from other films on this page and follows one '
               'request typed into Claude Code through research, script and voice, building, checking and a one-line '
               'revision. The film itself began with that same request.',
               '这个 skill 自己的发布片。片中播放的是本页其他影片的真实片段，并跟着一句在 Claude Code 里打出的请求，'
               '走过调研、脚本和配音、制作、检查，以及一句话的修改。这部片本身就是从这句请求开始的。')),
    dict(cat='product', how='remotion', id='slide-maker-promo', lang='en',
         title=('slide-maker launch film', 'slide-maker 发布短片'),
         kind=('Launch film', '发布短片'),
         note=('A launch film for slide-maker, cut to its music. Every deck page on screen is a real page the tool '
               'made, not a mock-up.',
               '为 slide-maker 做的发布片，按配乐剪辑。画面里的每一页幻灯片都是这个工具真实做出来的，不是示意图。')),
    dict(cat='product', how='director', id='grok-bot-explainer', lang='en',
         title=('Grok Bot launch film', 'Grok Bot 发布短片'),
         kind=('Product launch', '产品发布'),
         note=('You close the lid and Grok Bot’s Bots keep working through the night on their own cloud computer; at '
               '7:58 AM the work is waiting on your phone. The phone and app screens follow the official screenshots; '
               'the files and emails on them are demo content. Independent, not affiliated with xAI.',
               '合上笔记本，Grok Bot 的 Bot 们在自己的云端电脑上通宵干活；早上 7:58，做好的事已经在手机上等你。'
               '手机和应用界面按官方截图还原，界面里的文件和邮件是示例内容。独立制作，与 xAI 无关。')),
    dict(cat='product', how='director', id='job-hunt-promo', lang='zh',
         title=('job-hunt launch film', 'job-hunt 发布短片'),
         kind=('Product launch', '产品发布'),
         note=('job-hunt, an open-source job-search skill for Claude Code and Codex, runs a whole job search, and every '
               'line it writes into your CV traces back to something you actually did: a thread from its logo ties '
               'each line to its source, and made-up ones are struck out. The Claude Code, Codex and shell windows '
               'are recorded from the real programs; the postings and CV on screen are demo content.',
               '开源求职 skill job-hunt（支持 Claude Code 和 Codex）替你跑完整个求职流程，它写进简历的每一句都能追溯到你真做过的事：'
               '一根从 logo 里抽出的线把每一句连回出处，编造的句子被划掉。片中的 Claude Code、Codex 和终端窗口都录自真实程序；'
               '屏幕上的岗位和简历是示例内容。')),
]

T = {
    'en': dict(
        htmllang='en', path='/', other='/cn/', other_label='中文',
        title='topic-to-video | Explainers, tutorials and product films',
        desc=f'Watch {len(FILMS)} films made with topic-to-video, an open-source AI skill by Addsum. Explore science explainers, software tutorials and product demos.',
        h1='Films made from a single request',
        lede=(f'All {len(FILMS)} films began with a single request in a chat. Addsum’s open-source AI skill '
              'topic-to-video researched each topic, wrote the script, designed the shots and rendered the film. '
              'For narrated films, it also recorded the voice-over.'),
        how_h='How they are made',
        how=[('Director', 'The default: research and script first, the voice recorded before any picture, one look '
                          'chosen for the whole film, built sequence by sequence as web pages captured in headless '
                          'Chrome, with real 3D from Blender where the subject needs it.'),
             ('Remotion', 'Each shot is a React component rendered frame by frame, picked from a library of 227 shot '
                          'designs or built for the film; heavier 3D shots rendered in Blender.'),
             ('HTML', 'Each beat is a web page built for the film, animated in headless Chrome and captured frame by '
                      'frame. Chrome is all it needs.')],
        how_tag={'director': 'Director', 'director3d': 'Director · Blender 3D', 'director_rec': 'Director · real app recording',
                 'remotion': 'Remotion', 'html': 'HTML'},
        github='View on GitHub',
        cats={
            'explainer': ('Explainers', 'Science and how-things-work films: one question, answered with the real '
                                        'mechanism, every number traced to a source.'),
            'tutorial': ('Tutorials', 'Software how-tos: the steps recorded from the real app, driven click by click, '
                                      'and edited as a lesson to the voice.'),
            'product': ('Product films', 'Launch and promo films for real products, built from the products’ own '
                                         'screens and assets.'),
        },
        langname={'en': 'English', 'zh': 'Chinese'},
        voice_tag=('Voice-over', 'Music only'),
        play='Play', close='Close',
        make_h='Make one', make_p='Install the skill in Claude Code, then ask it for a video about your topic.',
        copy='Copy', copied='Copied', copy_failed='Couldn’t copy. Select the command or press and hold to copy.',
        foot='Every film here was made with topic-to-video. Product names belong to their owners.',
        stats='We store the last visit date locally to count daily browsers. We count visits, views, video starts and completions, and install command copies. We use no analytics cookies and collect no clipboard text.',
    ),
    'zh': dict(
        htmllang='zh-CN', path='/cn/', other='/', other_label='English',
        title='topic-to-video 影片集｜科普讲解、软件教程与产品演示',
        desc=f'这里收录了用增和科技开源的 AI 技能 topic-to-video 制作的 {len(FILMS)} 部短片，涵盖科普讲解、软件操作教程和产品演示。每部片都附有制作说明。',
        h1='一句话请求做成的影片',
        lede=(f'这 {len(FILMS)} 部短片都从聊天里的一句请求开始。增和科技开源的 AI 技能 topic-to-video '
              '负责查资料、写脚本、设计镜头和渲染成片。需要旁白时，它也负责配音。'),
        how_h='怎么做出来的',
        how=[('导演式', '默认方式：先查资料、写稿，先录好配音再做画面，整部片选定一种视觉风格，按段落逐段搭建成网页、在无头 Chrome '
                        '里逐帧截取；题材需要时用 Blender 渲染真实 3D。'),
             ('Remotion', '每个镜头是一个 React 组件，用 Remotion 逐帧渲染；从 227 个镜头设计里挑选，或者为这部片新做，'
                          '较重的 3D 镜头交给 Blender 渲染。'),
             ('HTML', '每一段是为这部片写的网页，在无头 Chrome 里播放动画并逐帧截取。只需要 Chrome。')],
        how_tag={'director': '导演式', 'director3d': '导演式 · Blender 3D', 'director_rec': '导演式 · 真实软件录屏',
                 'remotion': 'Remotion', 'html': 'HTML'},
        github='在 GitHub 查看',
        cats={
            'explainer': ('讲解视频', '科普与原理讲解：一个问题，用真实的机制讲清楚，每个数字都有出处。'),
            'tutorial': ('操作教程', '软件怎么用：在真实软件里一步步点按、录下操作，再按旁白剪成一节课。'),
            'product': ('产品宣传视频', '为真实产品做的发布与宣传片，用的是产品自己的界面和素材。'),
        },
        langname={'en': '英文', 'zh': '中文'},
        voice_tag=('有声讲解', '纯配乐'),
        play='播放', close='关闭',
        make_h='自己做一部', make_p='把这个 skill 装进 Claude Code，然后告诉它你想讲的主题。',
        copy='复制', copied='已复制', copy_failed='未能复制，请选中或长按命令复制。',
        foot='本页影片均由 topic-to-video 制作。产品名称归各自所有者。',
        stats='浏览器在本地保存上次访问日期，用于统计每日去重浏览器数。本站统计访问、浏览、视频开播与播完、安装命令复制次数，不使用统计 Cookie，不收集复制的内容。',
    ),
}

INSTALL = 'git clone --depth 1 https://github.com/addsumtech/topic-to-video.git ~/.claude/skills/topic-to-video'


def ver(rel: str) -> str:
    """`rel?v=<content hash>`: the site is cached for 10 minutes under one URL, so a replaced film or poster would show
    the old file until then; a new hash is a new URL."""
    return rel + '?v=' + hashlib.sha1((ROOT / rel).read_bytes()).hexdigest()[:8]


def duration(p: Path) -> str:
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)],
                         capture_output=True, text=True, check=True).stdout.strip()
    s = int(float(out))
    return f'{s // 60}:{s % 60:02d}'


def page(lang: str, lengths: dict) -> str:
    t = T[lang]
    i = 0 if lang == 'en' else 1
    e = html.escape
    up = '' if lang == 'en' else '../'

    def film_title(f):
        return f['title'][i]

    strip = '\n'.join(
        f'<a class="frame {f["cat"]}" href="#{f["id"]}" data-film="{f["id"]}" aria-label="{e(t["play"])}: {e(film_title(f))}">'
        f'<img src="{up}{ver(f'posters/{f["id"]}.jpg')}" alt="" width="1280" height="720" loading="eager"></a>'
        for f in FILMS)

    sections = []
    for tier in ('explainer', 'tutorial', 'product'):
        name, blurb = t['cats'][tier]
        cards = []
        for f in FILMS:
            if f['cat'] != tier:
                continue
            voiced = f.get('voice', True)
            tag = (f'<span class="tag {"voice" if voiced else "music"}">'
                   f'{e(t["voice_tag"][0 if voiced else 1])}</span>')
            meta = (f'{tag}{e(f["kind"][i])}, {e(t["how_tag"][f["how"]])}, {e(t["langname"][f["lang"]])}, '
                    f'{lengths[f["id"]]}')
            cards.append(
                f'<article class="film" id="{f["id"]}">'
                f'<button class="poster" type="button" data-film="{f["id"]}" aria-label="{e(t["play"])}: {e(film_title(f))}">'
                f'<img src="{up}{ver(f'posters/{f["id"]}.jpg')}" alt="" width="1280" height="720" loading="lazy">'
                f'<span class="play" aria-hidden="true"></span></button>'
                f'<h3>{e(film_title(f))}</h3><p class="meta">{meta}</p><p class="note">{e(f["note"][i])}</p></article>')
        sections.append(
            f'<section class="tier {tier}" id="{tier}" aria-labelledby="{tier}-h">'
            f'<div class="tier-head"><h2 id="{tier}-h">{e(name)}</h2><p>{e(blurb)}</p></div>'
            f'<div class="films">{"".join(cards)}</div></section>')

    data = {f['id']: dict(title=film_title(f), note=f['note'][i], src=up + ver(f'films/{f["id"]}.mp4'),
                          poster=up + ver(f'posters/{f["id"]}.jpg')) for f in FILMS}
    url = SITE + t['path']
    collection = {
        '@context': 'https://schema.org', '@type': 'CollectionPage',
        'url': url, 'name': t['title'], 'description': t['desc'], 'inLanguage': t['htmllang'],
        'publisher': {'@type': 'Organization', '@id': 'https://addsumtech.com/#org',
                      'name': 'Addsum', 'alternateName': '增和科技', 'url': 'https://addsumtech.com/'},
        'about': {'@type': 'SoftwareApplication', '@id': 'https://addsumtech.com/#topic-to-video',
                  'name': 'topic-to-video', 'url': REPO},
        'mainEntity': {
            '@type': 'ItemList', 'numberOfItems': len(FILMS),
            'itemListElement': [
                {'@type': 'ListItem', 'position': n, 'name': film_title(f), 'url': url + '#' + f['id']}
                for n, f in enumerate(FILMS, 1)
            ],
        },
    }

    return f'''<!doctype html>
<html lang="{t["htmllang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(t["title"])}</title>
<meta name="description" content="{e(t["desc"])}">
<link rel="canonical" href="{url}">
<link rel="alternate" hreflang="en" href="{SITE}/">
<link rel="alternate" hreflang="zh-CN" href="{SITE}/cn/">
<link rel="alternate" hreflang="x-default" href="{SITE}/">
<meta property="og:type" content="website">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{e(t["title"])}">
<meta property="og:description" content="{e(t["desc"])}">
<meta property="og:image" content="{SITE}/{ver(f'posters/{FILMS[0]["id"]}.jpg')}">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(collection, ensure_ascii=False).replace('<', r'\u003c')}</script>
<link rel="icon" href="{up}favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{up}site.css">
<script defer src="/analytics.js"></script>
</head>
<body>
<header class="bar wrap">
  <a class="brand" href="{t["path"]}"><img src="{up}favicon.svg" alt="" width="28" height="28"><span>topic-to-video</span></a>
  <nav>
    <a href="#explainer">{e(t["cats"]["explainer"][0])}</a><a href="#tutorial">{e(t["cats"]["tutorial"][0])}</a><a href="#product">{e(t["cats"]["product"][0])}</a>
    <a class="lang" href="{up if lang == "zh" else ""}{t["other"].lstrip("/")}" hreflang="{"zh-CN" if lang == "en" else "en"}">{t["other_label"]}</a>
    <a class="gh" href="{REPO}">{e(t["github"])}</a>
  </nav>
</header>
<main>
  <div class="intro wrap">
    <h1>{e(t["h1"])}</h1>
    <p class="lede">{e(t["lede"])}</p>
  </div>
  <nav class="strip" aria-label="Films" style="--n: {len(FILMS)}">{strip}</nav>
  <div class="wrap">{"".join(sections)}</div>
  <section class="how wrap" aria-labelledby="how-h">
    <h2 id="how-h">{e(t["how_h"])}</h2>
    <dl>{"".join(f"<dt>{e(k)}</dt><dd>{e(v)}</dd>" for k, v in t["how"])}</dl>
  </section>
  <section class="make wrap" aria-labelledby="make-h">
    <h2 id="make-h">{e(t["make_h"])}</h2>
    <p>{e(t["make_p"])}</p>
    <div class="cmd"><code>{e(INSTALL)}</code><button type="button" class="copy" data-done="{e(t["copied"])}">{e(t["copy"])}</button></div>
    <p class="copy-hint" role="status" hidden>{e(t["copy_failed"])}</p>
  </section>
</main>
<footer class="wrap"><p>{e(t["foot"])} <a href="{REPO}">GitHub</a> · MIT</p>
<p class="stats">{e(t["stats"])}</p></footer>
<dialog class="player" aria-labelledby="player-title">
  <div class="screen"><video controls playsinline preload="none"></video></div>
  <div class="caption"><h2 id="player-title"></h2><p></p>
  <button type="button" class="close">{e(t["close"])}</button></div>
</dialog>
<script>window.FILMS = {json.dumps(data, ensure_ascii=False)};</script>
<script src="{up}site.js"></script>
</body>
</html>
'''


def main():
    missing = [p for f in FILMS for p in (ROOT / 'films' / f'{f["id"]}.mp4', ROOT / 'posters' / f'{f["id"]}.jpg')
               if not p.exists()]
    if missing:
        sys.exit('missing: ' + ', '.join(str(p.relative_to(ROOT)) for p in missing))
    lengths = {f['id']: duration(ROOT / 'films' / f'{f["id"]}.mp4') for f in FILMS}
    (ROOT / 'index.html').write_text(page('en', lengths), encoding='utf-8')
    (ROOT / 'cn').mkdir(exist_ok=True)
    (ROOT / 'cn' / 'index.html').write_text(page('zh', lengths), encoding='utf-8')
    print('built index.html, cn/index.html:', ', '.join(f'{k} {v}' for k, v in lengths.items()))


if __name__ == '__main__':
    main()
