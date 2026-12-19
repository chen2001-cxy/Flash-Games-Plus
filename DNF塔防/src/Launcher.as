package {
    import flash.display.*;
    import flash.events.*;
    import flash.net.*;
    import flash.system.*;
    import flash.text.*;
    import flash.ui.Keyboard;
    import flash.utils.*;

    [SWF(width="660", height="562", frameRate="24", backgroundColor="#222831")]
    public class Launcher extends Sprite {
        [Embed(source="../.tools/代码.swf", mimeType="application/octet-stream")]
        private var CodeBytes:Class;
        [Embed(source="../.tools/素材.swf", mimeType="application/octet-stream")]
        private var ArtBytes:Class;
        private var gameLoader:Loader = new Loader();
        private var codeLoader:Loader = new Loader();
        private var cfg:Object;
        private var store:SharedObject;
        private var bar:Sprite = new Sprite();
        private var panel:Sprite = new Sprite();
        private var status:TextField;
        private var recordsButton:Sprite;
        private var watched:Boolean = false;
        private var hint:TextField;
        private var selected:Object;
        private var fired:Dictionary = new Dictionary(true);

        public function Launcher() {
            if (stage) init(); else addEventListener(Event.ADDED_TO_STAGE, init);
        }
        private function label(s:String, size:int, color:uint):TextField {
            var t:TextField = new TextField();
            t.defaultTextFormat = new TextFormat("_sans", size, color);
            t.selectable = false;
            t.autoSize = TextFieldAutoSize.LEFT;
            t.text = s;
            return t;
        }
        private function button(s:String, x:int, fn:Function):Sprite {
            var b:Sprite = new Sprite();
            b.graphics.beginFill(0x42546A);
            b.graphics.drawRoundRect(0, 0, 92, 24, 6);
            b.graphics.endFill();
            var t:TextField = label(s, 13, 0xFFFFFF);
            t.x = (92 - t.width) / 2; t.y = 2;
            b.addChild(t); b.buttonMode = true; b.x = x; b.y = 4;
            b.addEventListener(MouseEvent.CLICK, fn);
            return b;
        }
        private function init(e:Event = null):void {
            removeEventListener(Event.ADDED_TO_STAGE, init);
            stage.scaleMode = StageScaleMode.SHOW_ALL;
            stage.align = StageAlign.TOP_LEFT;
            try {
                store = SharedObject.getLocal("DNFTowerRecords_v1");
                if (!store.data.records) store.data.records = [];
            } catch (err:Error) { store = null; }
            LoaderInfo.prototype["__stage"] = stage;
            LoaderInfo.prototype["__parameters__"] = loaderInfo.parameters;
            LoaderInfo.prototype["__url__"] = loaderInfo.url;
            bar.graphics.beginFill(0x222831);
            bar.graphics.drawRect(0, 0, 660, 32);
            bar.graphics.endFill();
            var title:TextField = label("DNF 塔防", 15, 0xFFFFFF);
            title.x = 10; title.y = 4; bar.addChild(title);
            status = label("", 13, 0xB8CCD9); status.x = 105; status.y = 5;
            bar.addChild(status);
            recordsButton = button("成绩记录", 558, toggleRecords);
            bar.addChild(recordsButton);
            gameLoader.y = 32; addChild(gameLoader); addChild(bar);
            hint = label("点击职业查看合成配方", 14, 0xFFE19A);
            hint.x = 10; hint.y = 537; addChild(hint);
            addChild(panel); panel.visible = false;
            refreshStatus();
            stage.addEventListener(KeyboardEvent.KEY_DOWN, keyDown);
            stage.addEventListener(MouseEvent.CLICK, selectTower, true);
            addEventListener(Event.ENTER_FRAME, monitor);
            var context:LoaderContext = new LoaderContext(false, ApplicationDomain.currentDomain);
            if (context.hasOwnProperty("allowLoadBytesCodeExecution"))
                Object(context)["allowLoadBytesCodeExecution"] = true;
            codeLoader.contentLoaderInfo.addEventListener(Event.INIT, codeReady);
            codeLoader.contentLoaderInfo.addEventListener(IOErrorEvent.IO_ERROR, loadError);
            codeLoader.loadBytes(new CodeBytes() as ByteArray, context);
        }
        private function codeReady(e:Event):void {
            if (store && store.data.unlocked) {
                try { SharedObject.getLocal("data").data.level = 1; } catch (err:Error) {}
            }
            gameLoader.contentLoaderInfo.addEventListener(IOErrorEvent.IO_ERROR, loadError);
            var context:LoaderContext = new LoaderContext(false, ApplicationDomain.currentDomain);
            if (context.hasOwnProperty("allowLoadBytesCodeExecution"))
                Object(context)["allowLoadBytesCodeExecution"] = true;
            gameLoader.loadBytes(new ArtBytes() as ByteArray, context);
        }
        private function loadError(e:IOErrorEvent):void {
            status.text = "加载失败，请检查游戏文件";
        }
        private function monitor(e:Event):void {
            if (!cfg) {
                try {
                    var c:Class = getDefinitionByName("config.Config") as Class;
                    cfg = c["getInstance"]();
                } catch (err:Error) {}
            }
            if (!cfg) return;
            updateTowers();
            if (!watched && cfg.eventManager) {
                cfg.eventManager.addEventListener("victory", victory, false, -100);
                cfg.eventManager.addEventListener("gameover", defeat, false, -100);
                watched = true;
            }
            if (cfg.me) {
                var state:int = int(cfg.me.currentState);
                recordsButton.visible = state == 0 || state == 3 || state == 4;
                if (!recordsButton.visible && panel.visible) panel.visible = false;
            }
        }
        private function selectTower(e:MouseEvent):void {
            var d:DisplayObject = e.target as DisplayObject;
            while (d && d != this) {
                if ("tType" in d && "tLevel" in d && "getName" in d) {
                    selected = d;
                    return;
                }
                d = d.parent;
            }
        }
        private function updateTowers():void {
            if (!cfg.towerList) return;
            var it:Object = cfg.towerList.getListIterator();
            while (it.hasNext()) {
                var tower:Object = it.next();
                if (tower.tType != "JB" || !(tower is DisplayObjectContainer)) continue;
                var container:DisplayObjectContainer = tower as DisplayObjectContainer;
                for (var i:int = 0; i < container.numChildren; i++) {
                    var clip:MovieClip = container.getChildAt(i) as MovieClip;
                    if (!clip || getQualifiedClassName(clip) != "JB") continue;
                    // JB lacks the attack frame callback present on other special towers.
                    if (clip.currentFrame == 6 && !fired[clip] && "target" in clip) {
                        fired[clip] = true;
                        if (clip["target"] is Array) tower.doAttack(clip["target"]);
                    } else if (clip.currentFrame != 6) {
                        delete fired[clip];
                    }
                }
            }
            if (!selected || !(selected as DisplayObject).parent || !cfg.specialTowerArray) {
                hint.text = "点击职业查看合成配方";
                return;
            }
            var key:String = selected.getName();
            var directions:Array = recipeDirections(key);
            if (selected.canLevelUp) {
                var upgradedKey:String = selected.tType + (int(selected.tLevel) + 1);
                var upgraded:Array = recipeDirections(upgradedKey);
                if (upgraded.length) {
                    directions.push("升到" + (int(selected.tLevel) + 1) + "级后：" + upgraded.join("；"));
                }
            }
            hint.text = selected.getCHNNameAndLevel() + "  →  " +
                (directions.length ? directions.join("  |  ") : "无更高级合成");
            hint.scaleX = 1;
            if (hint.width > 645) hint.scaleX = 645 / hint.width;
        }
        private function recipeDirections(key:String):Array {
            var recipes:Array = [];
            for each (var recipe:Object in cfg.specialTowerArray) {
                if (recipe.source.indexOf(key) < 0) continue;
                var parts:Array = [];
                for each (var code:String in recipe.source) {
                    var name:String = code;
                    if (cfg.towerInfoXML) {
                        for each (var node:XML in cfg.towerInfoXML.type) {
                            if (String(node.type.@value) == code.charAt(0)) {
                                name = String(node.name.@value) + " " + code.substr(1) + "级";
                                break;
                            }
                        }
                    }
                    parts.push(name);
                }
                recipes.push(recipe.name + "（" + parts.join(" + ") + "）");
            }
            return recipes;
        }
        private function victory(e:Event):void {
            if (store) store.data.unlocked = true;
            try { SharedObject.getLocal("data").flush(); } catch (err:Error) {}
            record(true);
        }
        private function defeat(e:Event):void { record(false); }
        private function record(won:Boolean):void {
            if (!cfg || !cfg.me || !store) return;
            var wave:int = int(cfg.me.currentWave);
            var hp:int = Math.max(0, int(cfg.me.currentHealthPower));
            var bomb:int = cfg.isUseDestroy ? 0 : 1000;
            var score:int = (won ? 2400 + hp * 50 : wave * 50) + bomb + int(cfg.totalMoney) * 2;
            if (cfg.isBTMode) score = int(score * 1.3);
            var row:Object = {score:score, wave:wave, won:won, hard:Boolean(cfg.isBTMode),
                              date:new Date().toLocaleString()};
            var rows:Array = store.data.records as Array;
            if (!rows) rows = [];
            rows.push(row);
            rows.sortOn("score", Array.NUMERIC | Array.DESCENDING);
            // Keep up to ten results for each difficulty.
            var normal:int = 0; var hard:int = 0; var kept:Array = [];
            for each (var r:Object in rows) {
                if (r.hard ? ++hard <= 10 : ++normal <= 10) kept.push(r);
            }
            store.data.records = kept; store.data.last = row;
            try { store.flush(); } catch (err:Error) { status.text = "成绩保存失败"; }
            refreshStatus();
        }
        private function refreshStatus():void {
            var rows:Array = store ? store.data.records as Array : null;
            status.text = rows && rows.length ? "最高分 " + rows[0].score : "本地成绩尚无记录";
        }
        private function keyDown(e:KeyboardEvent):void {
            if (e.keyCode == Keyboard.F2) {
                if (recordsButton.visible) toggleRecords();
            } else if (e.keyCode == Keyboard.ESCAPE) panel.visible = false;
        }
        private function toggleRecords(e:MouseEvent = null):void {
            panel.visible = !panel.visible;
            if (!panel.visible) return;
            while (panel.numChildren) panel.removeChildAt(0);
            panel.graphics.clear();
            panel.graphics.beginFill(0x17212B, 0.97);
            panel.graphics.drawRoundRect(70, 55, 520, 445, 12);
            panel.graphics.endFill();
            var heading:TextField = label("本地成绩", 21, 0xFFFFFF);
            heading.x = 95; heading.y = 67; panel.addChild(heading);
            var close:Sprite = button("关闭", 481, toggleRecords);
            close.y = 67; panel.addChild(close);
            var lines:TextField = new TextField();
            lines.defaultTextFormat = new TextFormat("_sans", 14, 0xDCE6EF, false, null, null, null, null, null, null, null, null, 5);
            lines.width = 465; lines.height = 365; lines.x = 95; lines.y = 104;
            lines.multiline = true; lines.wordWrap = true; lines.selectable = false;
            var rows:Array = store ? store.data.records as Array : [];
            var text:String = "普通模式\n"; var i:int = 0; var r:Object;
            for each (r in rows) if (!r.hard) {
                text += (++i) + ".  " + r.score + " 分   第 " + r.wave + " 波   " + (r.won ? "通关" : "失败") + "\n";
            }
            if (!i) text += "暂无记录\n";
            text += "\n困难模式\n"; i = 0;
            for each (r in rows) if (r.hard) {
                text += (++i) + ".  " + r.score + " 分   第 " + r.wave + " 波   " + (r.won ? "通关" : "失败") + "\n";
            }
            if (!i) text += "暂无记录";
            lines.text = text; panel.addChild(lines);
        }
    }
}
