# 制作来源与文件清单

智核工坊独立制作本件数字家具。本件含人工智能辅助生成的模型、渲染图、脚本和说明，参数和验证结果见随附记录。

工程以空场景为起点。轮廓、几何节点、材质、灯光、相机、任务、说明与测量程序均为本件自制。三幅图由同一原生工程直接渲染。未导入外部家具资产、第三方贴图、客户生产资料或个人资料。制作工具本体不随本件分发。

下表逐项说明文件和工程内部数据的来源。各项的使用范围统一见 [RIGHTS.md](RIGHTS.md)，对应文件的字节摘要见 [SHA256SUMS](SHA256SUMS)。工程保留原生修改器、几何节点和驱动器，测量程序独立于工程，不随打开场景自动运行。

## 文件

|相对路径|生成记录|
|---|---|
|VERSION|本次工程版本入口，用于场景、原生文件和测量工具|
|README.md|按成品结构编写的操作说明|
|task.md|按本件参数关系设计的解题端任务|
|assets/TwinArch-v0.1.1.blend|本题全新原生工程，内部资产见后续两表|
|proof/01-default.png|本工程默认斜视，Cycles 本机渲染|
|proof/02-plan-W840-N9.png|本工程改参后的正交俯视渲染|
|proof/03-underside.png|本工程隐藏凳面与地面后从底部观察的渲染|
|verification/acceptance.md|根据实际改参步骤、口径和测量结果撰写|
|verification/measure.py|自编只读验证程序，含网格连通性、跨度、脚垫边界及双向接触面取样|
|verification/pad-tests.json|五份工程复测、25 次移位与 5 次接触面间隙的独立检查记录|
|verification/inventory.json|重开工程后枚举对象、父级、材质与节点组|
|verification/measurements.json|空目录重开、改参、反例及材质复验的结构化运行记录|
|verification/reopened.json|改参另存至空目录，用新进程重开及复位后的二次记录|
|RIGHTS.md|本件数字作品的使用范围说明|
|sources.md|按核对后的实际路径与 Blender 数据块生成的本清单|
|SHA256SUMS|按公开副本中的文件字节计算，不自哈希|

## 内置对象

|Blender 对象名|生成记录|
|---|---|
|01 Seat &#124; Slats|主控节点计算排条宽度、间距和首中心，按点实例化|
|02 Frame &#124; Left|弧角 U 形轮廓挤出，含上下横档，X 由主控宽度驱动|
|03 Frame &#124; Right|弧角 U 形轮廓挤出，含上下横档，X 由主控宽度驱动|
|04 Trim &#124; Front|矩形收边截面，几何节点读取主控净宽|
|05 Trim &#124; Rear|矩形收边截面，几何节点读取主控净宽|
|06 Support &#124; Front|托条实体截面，顶面 Z 为 418，跨度跟随主控|
|07 Support &#124; Rear|托条实体截面，顶面 Z 为 418，跨度跟随主控|
|08 Rack &#124; Seven rails|沿 Y 布置七个锚点，每道实体杆件宽度读取主控|
|09 Pad &#124; Left front|圆角脚垫，挂接对应侧框|
|10 Pad &#124; Left rear|圆角脚垫，挂接对应侧框|
|11 Pad &#124; Right front|圆角脚垫，挂接对应侧框|
|12 Pad &#124; Right rear|圆角脚垫，挂接对应侧框|
|13 Grip &#124; Left|弧边握把，挂接对应侧框|
|14 Grip &#124; Right|弧边握把，挂接对应侧框|
|15 Pins &#124; Left|四枚圆形装饰端头，挂接对应侧框|
|16 Pins &#124; Right|四枚圆形装饰端头，挂接对应侧框|
|Backdrop &#124; Ground|本件棚拍平面|
|Camera &#124; Perspective study|为本件设置的正交相机|
|Camera &#124; Plan|为本件设置的正交相机|
|Camera &#124; Underside|为本件设置的正交相机|
|Light &#124; Bounce|为本件设置的面光源|
|Light &#124; Edge|为本件设置的面光源|
|Light &#124; Front fill|为本件设置的面光源|
|Light &#124; North window|为本件设置的面光源|

## 原生节点组和材质

|数据块|生成记录|
|---|---|
|04 Trim &#124; Front &#124; Span|按主控净宽生成独立横向构件的原生节点组|
|05 Trim &#124; Rear &#124; Span|按主控净宽生成独立横向构件的原生节点组|
|06 Support &#124; Front &#124; Span|按主控净宽生成独立横向构件的原生节点组|
|07 Support &#124; Rear &#124; Span|按主控净宽生成独立横向构件的原生节点组|
|08 Rack &#124; Seven rails &#124; Span|按主控净宽生成独立横向构件的原生节点组|
|A &#124; Seat generator|排条宽度、首中心、节距与重复实例的原生节点组|
|M1 &#124; Oiled oak|程序噪波、长纤维色带与微凹凸|
|M2 &#124; Spruce powder coat|喷粉微凹凸与金属反射|
|M3 &#124; Graphite rubber|橡胶粗糙度与石墨色|
|M4 &#124; Satin brass|暖金属反射|
|Studio &#124; Ground|中性棚拍地面节点|
|Diffuse studio|程序世界背景和环境光|
