// Runs on the root timeline after the original initialization.
var exStore = SharedObject.getLocal("StarRich_Enhancement_v1", "/");
var exLevel = 3;
var exBasis = 0;
var exLevelNames = ["基础","普通","困难","挑战"];
var exBonus = [0,5,10,15];
var exAlliance = false;
var exAllianceOffered = false;
var exAllianceBonus = 0;
var exBoardPage = 0;
var exPendingState = null;
var exPendingButton = null;
var exPendingAction = null;
var exMenuWrap = null;
var exSpeed = 0;
var exRates = [1,2,4,8];
var exPanel = 0;
var exLastGame = null;
var exStart = 0;
var exStartDay = 0;
var exRecorded = false;
var exTurnPid = 0;
var exTurnActive = false;
var exUsed = 0;
var exTickets = [];
var exLastTickets = [];
var exToastUntil = 0;
var exUI = _root.createEmptyMovieClip("starEnhanceUI", 900001);
function exField(name, depth, x, y, w, h, size, color) {
    exUI.createTextField(name, depth, x, y, w, h);
    var f = exUI[name];
    f.selectable = false;
    f.multiline = true;
    f.wordWrap = true;
    var fmt = new TextFormat();
    fmt.font = "Microsoft YaHei";
    fmt.size = size;
    fmt.color = color;
    f.setNewTextFormat(fmt);
    return f;
}
function exBox(name, depth, x, y, w, h, color) {
    var m = exUI.createEmptyMovieClip(name, depth);
    m.beginFill(color, 90);
    m.moveTo(x,y); m.lineTo(x+w,y); m.lineTo(x+w,y+h);
    m.lineTo(x,y+h); m.lineTo(x,y); m.endFill();
    return m;
}
exBox("statusBG",1,420,49,375,24,0x17324d);
exField("status",2,425,50,365,23,14,0xffffff);
exBox("hintBG",3,4,49,410,24,0x17324d);
exField("hint",4,9,50,400,23,14,0xffffff);
exBox("panelBG",5,125,95,550,395,0x17324d);
exField("panelText",6,142,108,516,365,19,0xffffff);
exBox("toastBG",7,190,45,420,35,0x17324d);
exField("toast",8,200,49,402,29,17,0xffffff);
exUI.panelBG._visible = exUI.panelText._visible = false;
exUI.toastBG._visible = exUI.toast._visible = false;
var exBlock = exBox("chooseBlock",9,0,0,800,600,0x17324d);
exBlock._alpha = 1;
exBlock.onPress = function() {};
exBlock._visible = false;
var exChoices = [];
for (var exI=0;exI<4;exI++) {
    var exB = exBox("choice"+exI,10+exI,175,220+54*exI,450,44,0x25628a);
    exB.level = exI;
    exB.onRelease = function() {
        if (exPanel == 4) exAnswerAlliance(this.level == 0);
        else exStartChosen(this.level);
    };
    exB.useHandCursor = true;
    exB.createTextField("label",1,190,225+54*exI,420,36);
    var exF = exB.label;
    exF.selectable = false;
    var exFmt = new TextFormat();
    exFmt.font = "Microsoft YaHei";
    exFmt.size = 20;
    exFmt.color = 0xffffff;
    exF.setNewTextFormat(exFmt);
    exF.text = (exI+1)+". "+exLevelNames[exI]+"　+"+exBonus[exI]+"%";
    exB._visible = false;
    exChoices.push(exB);
}
function exChoose(show) {
    exPanel = show ? 3 : 0;
    exBlock._visible = show;
    exUI.panelBG._visible = exUI.panelText._visible = show;
    for (var i=0;i<4;i++) {
        exChoices[i]._visible = show;
        exChoices[i]._y = 0;
        exChoices[i].label.text = (i+1)+". "+exLevelNames[i]+"　+"+exBonus[i]+"%";
    }
    if (show) {
        exUI.panelText.text = "选择本局 AI 难度与分数加成\nF6 切换解锁依据　当前："+(exBasis == 0 ? "游戏天数" : "累计奖券")+
          "\n点击选项或按 1–4 开始，Esc 返回。";
    }
}
function exStartChosen(level) {
    if (exPendingButton == null) return;
    var b = exPendingButton;
    var action = exPendingAction;
    exPendingButton = null;
    exPendingAction = null;
    exLevel = level;
    exAlliance = false;
    exAllianceOffered = false;
    exAllianceBonus = 0;
    exPendingState = null;
    exChoose(false);
    action.apply(b,[]);
}
function exWatchMenu() {
    if (_root.startmenu == undefined) return;
    var b = _root.startmenu.bt;
    if (b == undefined || b.onRelease == undefined || b.onRelease == exMenuWrap) return;
    var original = b.onRelease;
    exMenuWrap = function() {
        if (this._parent.a_arr[0] == 0) {
            original.apply(this,[]);
            return;
        }
        exPendingButton = this;
        exPendingAction = original;
        exBasis = 0;
        exChoose(true);
    };
    b.onRelease = exMenuWrap;
}
function exSay(s) {
    exUI.toast.text = s;
    exUI.toastBG._visible = exUI.toast._visible = true;
    exToastUntil = getTimer() + 2200;
}
function exDay() {
    return Math.floor(new Date(year_id,month_id-1,day_id).getTime()/86400000);
}
function exReset() {
    exLastGame = _root.game;
    exStart = new Date().getTime();
    exStartDay = exDay();
    exRecorded = false;
    exTurnPid = 0; exTurnActive = false; exUsed = 0;
    exAlliance = false; exAllianceOffered = false; exAllianceBonus = 0;
    exTickets = []; exLastTickets = [];
    for (var i=1;i<=znum;i++) {
        exTickets[i] = 0;
        exLastTickets[i] = moneydate[i][3];
    }
    if (exPendingState != null) {
        exLevel = exPendingState.level;
        exBasis = exPendingState.basis;
        exStartDay = exPendingState.legacy ? exDay()-15 : exPendingState.startDay;
        if (exPendingState.tickets != undefined) exTickets = exPendingState.tickets.slice(0);
        exAlliance = exPendingState.alliance == true;
        exAllianceOffered = exPendingState.offered == true;
        exAllianceBonus = Number(exPendingState.allianceBonus) || 0;
        exPendingState = null;
    }
}
function exQuota(i) {
    var n = 0;
    if (exBasis == 0) {
        var days = exDay()-exStartDay;
        if (days >= 3) n++;
        if (days >= 8) n++;
        if (days >= 15) n++;
    } else {
        if (exTickets[i] >= 50) n++;
        if (exTickets[i] >= 150) n++;
        if (exTickets[i] >= 300) n++;
    }
    return Math.min(exLevel,n);
}
function exSample() {
    for (var i=1;i<=znum;i++) {
        var t = Number(moneydate[i][3]);
        if (t > exLastTickets[i]) exTickets[i] += t-exLastTickets[i];
        exLastTickets[i] = t;
    }
}
var exOldSave = GameToSave;
GameToSave = function(id,Tid) {
    var r = exOldSave.apply(this,arguments);
    if (Tid == 0) {
        delete exStore.data["slot"+id];
        exStore.flush();
    } else if (Tid == 11) {
        exStore.data["slot"+id] = {
            stamp:myso.data.save_arr[id-1][1],
            level:exLevel, basis:exBasis, startDay:exStartDay,
            tickets:exTickets.slice(0), alliance:exAlliance,
            offered:exAllianceOffered, allianceBonus:exAllianceBonus
        };
        exStore.flush();
    }
    return r;
};
var exOldLoad = SaveToGame;
SaveToGame = function(id,Tid) {
    if (Tid == 0) {
        var meta = exStore.data["slot"+id];
        var stamp = myso.data.save_arr[id-1][1];
        if (meta != undefined && meta.stamp == stamp) exPendingState = meta;
        else exPendingState = {level:3,basis:0,legacy:true};
        exLevel = exPendingState.level;
        exBasis = exPendingState.basis;
        exLastGame = null;
    }
    return exOldLoad.apply(this,arguments);
};
function exRemoveCard(a,k) {
    for (var j=k;j<a[0];j++) a[j] = a[j+1];
    a[a[0]] = 0;
    a[0]--;
}
function exAllied(a,b) {
    return a != b && exAlliance && playerdate[a][1] != 0 && playerdate[b][1] != 0;
}
function exEnemy(a,b) {
    return b > 0 && b != a && playerdate[b][3] != 9 && !exAllied(a,b);
}
function exThreat(a,b) {
    var top = 0;
    var second = 0;
    var leader = 0;
    for (var i=1;i<=znum;i++) {
        if (playerdate[i][3] == 9) continue;
        var v = Math.max(0,Number(moneydate[i][4]));
        if (v > top) { second = top; top = v; leader = i; }
        else if (v > second) second = v;
    }
    return b == leader && top >= Math.max(second*1.2,second+3000) ? 1.8 : 1;
}
function exHere() {
    var x = int(game["player"+pid]._x/XL);
    var y = int(game["player"+pid]._y/YL);
    if (mapdate[y] == undefined) return 0;
    var id = mapdate[y][x];
    var b = builddate[id];
    if (b == undefined || b[1] != 16) return 0;
    return b[3]%2 == 1 ? id : id-1;
}
function exStreet(id) {
    var list = [];
    if (!id) return list;
    var b = builddate[id];
    var first = id-b[3]+1;
    for (var i=first;i<first+16 && i<builddate.length;i++) {
        var p = builddate[i];
        if (p[2] != b[2]) break;
        if (p[3]%2 == 1) list.push(i);
    }
    return list;
}
function exSetLevel(id,level) {
    var b = builddate[id];
    var old = b[4];
    var owner = b[0];
    var clip = game[b[12]];
    if (clip == undefined && level > 0) {
        var ground = builddate[id+1];
        var brand = game[ground[12]];
        if (brand != undefined) { brand.swapDepths(100); brand.removeMovieClip(); }
        house_num++;
        var name = "house"+house_num;
        clip = game.attachMovie("house",name,100+house_num);
        if (clip == undefined) return;
        clip._x = b[13]*XL; clip._y = b[14]*YL;
        clip.swapDepths(30000+clip._y*3000/YL+clip._x*30/XL);
        b[12] = name;
    }
    if (clip != undefined) {
        clip.land.gotoAndStop(owner > 0 ? owner : 7);
        clip.gotoAndStop((b[6]-1)*10+level+1);
    }
    b[4] = level;
    if (owner > 0 && old == 0 && level > 0) moneydate[owner][10]++;
    if (owner > 0 && old > 0 && level == 0) moneydate[owner][10]--;
}
// Return a useful action for each card. Street cards require standing on that street.
function exPlan(c) {
    var own = Number(moneydate[pid][1]);
    var best = null;
    function consider(value,target,plot) {
        if (value > 0 && (best == null || value > best.value))
            best = {value:value,target:target,plot:plot};
    }
    if (c == 5 && dice_id == 0) consider(1200,0,0);
    if (c == 22 && (playerdate[pid][5] == 3 || playerdate[pid][5] == 5))
        consider(2500,0,0);
    if (c == 6 || c == 7) {
        var me = game["player"+pid];
        var mx = int(me._x/XL);
        var my = int(me._y/YL);
        for (var i=1;i<builddate.length;i++) {
            var b = builddate[i];
            if (b[1] != 29 || b[10] != 0) continue;
            var selfDist = Math.abs(b[13]-mx)+Math.abs(b[14]-my);
            if (selfDist <= 2) continue;
            var occupied = false;
            for (var j=1;j<=znum;j++) {
                if (playerdate[j][3] == 9) continue;
                var p = game["player"+j];
                if (int(p._x/XL) == b[13] && int(p._y/YL) == b[14]) occupied = true;
            }
            if (occupied) continue;
            for (var j=1;j<=znum;j++) {
                if (!exEnemy(pid,j)) continue;
                var p = game["player"+j];
                var dist = Math.abs(b[13]-int(p._x/XL))+Math.abs(b[14]-int(p._y/YL));
                if (dist <= 5) consider((6-dist)*160*exThreat(pid,j),j,i);
            }
        }
    }
    if (c == 11) {
        var id = exHere();
        if (id) {
            var b = builddate[id];
            var cost = (b[8]+(b[4]+1)*(b[4]+1)*100)*price_id;
            if (exEnemy(pid,b[0]) && own >= cost)
                consider((b[8]+b[4]*800)*exThreat(pid,b[0]),b[0],id);
        }
    }
    if (c == 25 || c == 26 || c == 33) {
        for (var j=1;j<=znum;j++) {
            if (!exEnemy(pid,j)) continue;
            var other = Number(moneydate[j][1]);
            var gain = c == 25 ? other-own : c == 26 ? (other-own)*0.15 : Math.floor(other/10);
            consider(gain*exThreat(pid,j),j,0);
        }
    }
    if (c == 15 || c == 20) {
        for (var i=1;i<builddate.length;i++) {
            var b = builddate[i];
            if (b[1] != 16 || b[3]%2 != 1 || b[4] <= 0 || !exEnemy(pid,b[0])) continue;
            var loss = c == 15 ? b[4]*400 : b[4]*(b[4]+1)*200;
            consider(loss*exThreat(pid,b[0]),b[0],i);
        }
    }
    if (c == 14 || c == 18 || c == 19) {
        var here = exHere();
        var street = exStreet(here);
        var value = 0;
        for (var k=0;k<street.length;k++) {
            var b = builddate[street[k]];
            var owner = b[0];
            var friend = owner == pid || (owner > 0 && exAllied(pid,owner));
            var enemy = exEnemy(pid,owner);
            var weight = friend ? 1 : enemy ? -exThreat(pid,owner) : 0;
            if (c == 14) value += weight*b[8]*0.2;
            if (c == 18 && b[4] < 5) value += weight*500;
            if (c == 19 && b[4] > 0) value -= weight*500;
        }
        consider(value,0,here);
    }
    return best;
}
function exApply(c,plan) {
    var t = plan.target;
    if (c == 5) dice_id = 6;
    else if (c == 6 || c == 7) {
        var b = builddate[plan.plot];
        var name = c == 6 ? "balk" : "mine";
        balk_num++;
        var clip = game.attachMovie(name,name+balk_num,123);
        clip._x = b[13]*XL; clip._y = b[14]*YL;
        clip.swapDepths(30000+clip._y*3000/YL+clip._x*30/XL+1);
        if (c == 6) clip.gotoAndStop(b[6]);
        b[10] = c; b[11] = name+balk_num;
    } else if (c == 11) {
        var id = plan.plot;
        var b = builddate[id];
        var old = b[0];
        var street = b[2];
        var cost = (b[8]+(b[4]+1)*(b[4]+1)*100)*price_id;
        moneydate[pid][1] -= cost;
        moneydate[old][2] += cost;
        moneydate[pid][9]++; moneydate[old][9]--;
        if (b[4] > 0) { moneydate[pid][10]++; moneydate[old][10]--; }
        var from = housedate[old][street];
        for (var j=0;j<from[0];j++) {
            if (from[1][j] == id) {
                from[1].splice(j,1); from[1].push(0); from[0]--; break;
            }
        }
        var to = housedate[pid][street];
        to[1][to[0]] = id; to[0]++;
        b[0] = pid;
        if (game[b[12]] != undefined) game[b[12]].land.gotoAndStop(pid);
    }
    else if (c == 22) {
        setnpc(playerdate[pid][5]);
        playerdate[pid][5] = 0; playerdate[pid][6] = 0;
        game["player"+pid].npcz.gotoAndStop(1);
    } else if (c == 25) moneydate[pid][1] = moneydate[t][1];
    else if (c == 26) moneydate[t][1] = moneydate[pid][1];
    else if (c == 33) {
        var tax = Math.floor(moneydate[t][1]/10);
        moneydate[t][1] -= tax; moneydate[pid][1] += tax;
    } else if (c == 15 || c == 20) {
        var b = builddate[plan.plot];
        exSetLevel(plan.plot,c == 15 ? b[4]-1 : 0);
    } else {
        var street = exStreet(plan.plot);
        var price = int(builddate[plan.plot][8]*1.2/10)*10;
        for (var i=0;i<street.length;i++) {
            var id = street[i];
            var b = builddate[id];
            if (c == 14) b[8] = price;
            if (c == 18 && b[4] < 5) exSetLevel(id,b[4]+1);
            if (c == 19 && b[4] > 0) exSetLevel(id,b[4]-1);
        }
    }
}
function exUseAI() {
    var a = pcarddate[pid-1];
    if (!a) return;
    while (exUsed < exQuota(pid)) {
        var pick = 0;
        var best = null;
        for (var k=1;k<=a[0];k++) {
            var plan = exPlan(a[k]);
            if (plan != null && (best == null || plan.value > best.value)) {
                pick = k; best = plan;
            }
        }
        if (pick == 0) break;
        var c = a[pick];
        exApply(c,best);
        exRemoveCard(a,pick);
        exUsed++;
        exSay(playerdate[pid][0]+(best.target > 0 ? " 对 "+playerdate[best.target][0] : "")+" 使用 "+carddate[c][0]);
    }
}
function exBuyAI() {
    var a = pcarddate[pid-1];
    if (!a) return;
    var supported = [5,6,7,11,14,15,18,19,20,22,25,26,33];
    var offers = [5,6,7,5,9,6];
    var pool = [];
    for (var i=0;i<supported.length;i++)
        if (carddate[supported[i]][3] != 0) pool.push(supported[i]);
    if (pool.length == 0) return;
    for (var i=0;i<6;i++) offers.push(pool[random(pool.length)]);
    // The shop has a finite stock. Purchase limits depend on coupons and hand space.
    while (a[0] < 24) {
        var pick = -1;
        var value = 0;
        for (var j=0;j<offers.length;j++) {
            var c = offers[j];
            var allowed = false;
            for (var k=0;k<supported.length;k++) if (supported[k] == c) allowed = true;
            if (!allowed || carddate[c][1] > moneydate[pid][3]) continue;
            var copies = 0;
            for (var k=1;k<=a[0];k++) if (a[k] == c) copies++;
            var v = (c == 33 || c == 25 || c == 20 ? 4 : c == 19 || c == 18 ? 3 : 2)/(1+copies);
            if (v > value) { value = v; pick = j; }
        }
        if (pick < 0) break;
        var chosen = offers[pick];
        moneydate[pid][3] -= carddate[chosen][1];
        a[0]++; a[a[0]] = chosen;
        offers[pick] = 0;
    }
}
var exOldShop = end_pg20;
end_pg20 = function() {
    if (tenor_id == 0 && playerdate[pid][1] != 0) exBuyAI();
    return exOldShop.apply(this,arguments);
};
// Let allied AI use the normal investment flow on a teammate's land.
var exOldLand = end_pg16;
end_pg16 = function() {
    if (!exAlliance || playerdate[pid][1] == 0 || ppid == undefined)
        return exOldLand.apply(this,arguments);
    var row = mapdate[ppid._y/YL];
    var id = row == undefined ? 0 : row[ppid._x/XL];
    var b = builddate[id];
    if (b == undefined || b[0] <= 0 || !exAllied(pid,b[0]))
        return exOldLand.apply(this,arguments);
    var owner = b[0];
    var actorCount = moneydate[pid][10];
    b[0] = pid;
    var r = exOldLand.apply(this,arguments);
    b[0] = owner;
    var delta = moneydate[pid][10]-actorCount;
    if (delta != 0) {
        moneydate[pid][10] -= delta;
        moneydate[owner][10] += delta;
    }
    if (game[b[12]] != undefined) game[b[12]].land.gotoAndStop(owner);
    return r;
};
function exOfferAlliance() {
    if (exAllianceOffered || playerdate[pid][1] != 0 || playerdate[pid][3] != 0) return;
    var humans = 0;
    var alive = 0;
    var bots = 0;
    for (var i=1;i<=znum;i++) {
        if (playerdate[i][1] == 0) humans++;
        if (playerdate[i][3] != 9) {
            alive++;
            if (playerdate[i][1] != 0) bots++;
        }
    }
    if (humans != 1 || alive != 3 || bots != 2 || znum <= alive) return;
    asset_pg();
    var rival = 0;
    for (var i=1;i<=znum;i++)
        if (exEnemy(pid,i)) rival = Math.max(rival,Number(moneydate[i][4]));
    var me = Number(moneydate[pid][4]);
    exAllianceBonus = me >= Math.max(rival*1.2,rival+3000) ? 5 : 15;
    exAllianceOffered = true;
    exPanel = 4;
    exBlock._visible = true;
    exUI.panelBG._visible = exUI.panelText._visible = true;
    exUI.panelText.text = "是否挑战双 AI 联盟？\n两名 AI 结盟，可协助升级队友地产。\n人类通关额外加成 +"+exAllianceBonus+"%。";
    exChoices[0]._visible = exChoices[1]._visible = true;
    exChoices[0].label.text = "1. 接受挑战";
    exChoices[1].label.text = "2. 保持当前阵营";
}
function exAnswerAlliance(accept) {
    exAlliance = accept;
    if (!accept) exAllianceBonus = 0;
    exChoose(false);
    if (accept) exSay("双 AI 联盟已成立");
}
var exOldMove = goload_pg;
goload_pg = function() {
    var r = exOldMove.apply(this,arguments);
    lx *= exRates[exSpeed]; ly *= exRates[exSpeed];
    return r;
};
function exRankRows() {
    var rows = exStore.data.rows;
    if (rows == undefined) rows = [];
    var changed = false;
    for (var i=0;i<rows.length;i++) {
        var v = rows[i];
        if (v.kind == undefined) { v.kind = "人类"; changed = true; }
        if (v.rawScore == undefined) {
            v.rawScore = Number(v.score);
            var valid = typeof(v.level) == "number" && v.level >= 0 && v.level <= 3 && int(v.level) == v.level;
            if (!valid) v.level = -1;
            v.bonus = valid ? exBonus[v.level] : 0;
            v.score = Math.round(v.rawScore*(100+v.bonus)/100);
            changed = true;
        }
    }
    if (changed) {
        rows.sort(function(a,b) { return b.score-a.score || a.seconds-b.seconds; });
        exStore.data.rows = rows;
        exStore.flush();
    }
    return rows;
}
function exRecord() {
    if (exRecorded) return;
    exRecorded = true;
    var win = 0;
    var best = -Infinity;
    for (var i=1;i<=znum;i++) {
        if (playerdate[i][3] == 9) continue;
        var score = Number(moneydate[i][4]);
        if (score > best) { best = score; win = i; }
    }
    if (win == 0) return;
    var rows = exRankRows();
    var seconds = Math.max(0,Math.floor((new Date().getTime()-exStart)/1000));
    var human = playerdate[win][1] == 0;
    var extra = human ? exAllianceBonus : 0;
    var bonus = exBonus[exLevel]+extra;
    rows.push({name:playerdate[win][0],rawScore:best,score:Math.round(best*(100+bonus)/100),
        bonus:bonus,allianceBonus:extra,kind:human ? "人类" : "AI",
        seconds:seconds,days:Math.max(0,exDay()-exStartDay),level:exLevel});
    rows.sort(function(a,b) { return b.score-a.score || a.seconds-b.seconds; });
    if (rows.length > 10) rows.splice(10);
    exStore.data.rows = rows;
    exStore.flush();
}
var exOldRun = run;
run = function() {
    if (_root.game != undefined && _root.game != exLastGame) exReset();
    if (exPanel == 4) return;
    if (exLastGame != null && moneydate != undefined) {
        exSample();
        var active = sport_id == 0 && begin_id == 1 && system_id == 0;
        if (active && (!_root.exTurnActive || exTurnPid != pid)) {
            exTurnPid = pid; exUsed = 0;
            if (playerdate[pid][1] != 0 && playerdate[pid][3] == 0) {
                asset_pg();
                exUseAI();
            }
        }
        exTurnActive = active;
        if (active) {
            exOfferAlliance();
            if (exPanel == 4) return;
        }
    }
    var r = exOldRun.apply(this,arguments);
    if (_root.gamewin != undefined || _root.gameover != undefined ||
        (_root.bank != undefined && _root.bank._currentframe >= 6)) {
        asset_pg();
        exRecord();
    }
    return r;
};
function exPanelRefresh() {
    exUI.panelBG._visible = exUI.panelText._visible = exPanel != 0;
    if (exPanel == 2) {
        var s = "通关榜 · 本机前十\n按加成后分数排序，同分按用时排序\n\n";
        var rows = exRankRows();
        var pages = Math.max(1,Math.ceil(rows.length/5));
        if (exBoardPage >= pages) exBoardPage = 0;
        if (rows.length == 0) s += "暂无通关记录。\n";
        else for (var i=exBoardPage*5;i<Math.min(rows.length,exBoardPage*5+5);i++) {
            var v = rows[i];
            var name = v.level >= 0 && v.level <= 3 ? exLevelNames[v.level] : "未知";
            s += (i+1)+". "+v.name+"（"+v.kind+"）　"+name+"　"+v.score+" 分\n";
            s += "    原始 "+v.rawScore+"　加成 +"+v.bonus+"%　"+
                Math.floor(v.seconds/60)+"分"+(v.seconds%60)+"秒\n";
        }
        s += "\n第 "+(exBoardPage+1)+"/"+pages+" 页　F5 翻页　F4 关闭";
        exUI.panelText.text = s;
    }
}
var exKey = {};
function exCycleSpeed() {
    var old = exRates[exSpeed];
    exSpeed = (exSpeed+1)%exRates.length;
    if (sport_id == 1) { lx = lx/old*exRates[exSpeed]; ly = ly/old*exRates[exSpeed]; }
    exSay("移动速度 "+exRates[exSpeed]+"x");
}
var exSpeedHit = exBox("speedHit",19,420,49,80,24,0x17324d);
exSpeedHit._alpha = 1;
exSpeedHit.onRelease = function() { exCycleSpeed(); };
exSpeedHit.useHandCursor = true;
exKey.onKeyDown = function() {
    var k = Key.getCode();
    if (exPanel == 4) {
        if (k == 49 || k == 89) exAnswerAlliance(true);
        else if (k == 50 || k == 78 || k == 27) exAnswerAlliance(false);
        return;
    }
    if (k == 113) {
        exCycleSpeed();
    } else if (exPanel == 3 && k >= 49 && k <= 52) {
        exStartChosen(k-49);
    } else if (exPanel == 3 && k == 117) {
        exBasis = 1-exBasis; exChoose(true);
    } else if (exPanel == 3 && k == 27) {
        exPendingButton = null; exPendingAction = null; exChoose(false);
    } else if (k == 115 && exPanel != 3) {
        exPanel = exPanel == 2 ? 0 : 2;
        exBoardPage = 0;
        exPanelRefresh();
    } else if (k == 116 && exPanel == 2) {
        exBoardPage = (exBoardPage+1)%Math.max(1,Math.ceil(exRankRows().length/5));
        exPanelRefresh();
    } else if (k == 27 && exPanel != 0) {
        exPanel = 0; exPanelRefresh();
    }
};
Key.addListener(exKey);
exUI.onEnterFrame = function() {
    exWatchMenu();
    // The bank settlement advances on its own timeline while the root is stopped.
    if (!exRecorded && _root.bank != undefined && _root.bank._currentframe >= 6) {
        asset_pg();
        exRecord();
    }
    var difficulty = _root.game != undefined && exLastGame != null ? "  AI "+exLevelNames[exLevel]+"（+"+exBonus[exLevel]+"%）"+(exAlliance ? " 联盟+"+exAllianceBonus+"%" : "") : "";
    exUI.status.text = "F2 "+exRates[exSpeed]+"x  F4 榜单"+difficulty;
    if (getTimer() > exToastUntil) exUI.toastBG._visible = exUI.toast._visible = false;
    var label = "";
    if (_root.game != undefined && system_id == 0 && sport_id == 0 && begin_id == 1) {
        var x = Math.floor((_root._xmouse-_root.game._x)/XL);
        var y = Math.floor((_root._ymouse-_root.game._y)/YL);
        if (mapdate[y] != undefined && mapdate[y][x] != undefined) {
            var id = mapdate[y][x];
            var b = builddate[id];
            if (b != undefined && b[1] == 16) {
                var p = b[3]%2 == 1 ? b : builddate[id-1];
                if (p != undefined) {
                    var owner = p[0] > 0 ? playerdate[p[0]][0] : "无主";
                    label = p[7]+"　地价 "+p[8]+"　地主 "+owner+"　坐标 "+x+","+y;
                }
            }
        }
    }
    exUI.hint.text = label;
    exUI.hintBG._visible = exUI.hint._visible = label != "";
};
