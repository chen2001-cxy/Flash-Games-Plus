using System;
using System.IO;
using System.Drawing;
using System.Diagnostics;
using System.Windows.Forms;
using System.Web.Script.Serialization;

public class Game {
    public string name, tag, color, desc, tip, entry, work;
    public string[] files;
}

class Lobby : Form {
    static readonly string Root = AppDomain.CurrentDomain.BaseDirectory;
    const string Player = "FlashPlayer34_SA.exe";
    readonly Label hint;
    string chosen;
    readonly Game[] games;

    static string Local(string parent, string relative) {
        string path = Path.GetFullPath(Path.Combine(parent, relative));
        if (Path.IsPathRooted(relative) || !path.StartsWith(parent.TrimEnd('\\') + "\\", StringComparison.OrdinalIgnoreCase))
            throw new InvalidDataException("清单中的路径超出游戏目录");
        return path;
    }
    static string Folder(Game g) { return Local(Root, g.name); }
    static string Work(Game g) { return String.IsNullOrEmpty(g.work) ? Folder(g) : Local(Folder(g),g.work); }
    string FindPlayer(Game g) {
        foreach (string p in new[]{chosen, Path.Combine(Root,Player), Path.Combine(Folder(g),Player)})
            if (File.Exists(p)) return p;
        return null;
    }
    static string Missing(Game g) {
        string dir = Folder(g);
        if (!g.entry.EndsWith(".swf", StringComparison.OrdinalIgnoreCase))
            throw new InvalidDataException("游戏入口应为 SWF");
        if (!File.Exists(Local(dir,g.entry))) return Local(dir,g.entry);
        foreach (string file in g.files)
            if (!File.Exists(Local(dir,file))) return Local(dir,file);
        return Directory.Exists(Work(g)) ? null : Work(g);
    }
    void RefreshGames() {
        bool need = false;
        foreach (Control card in Controls) {
            if (!(card is Panel)) continue;
            Button b = (Button)card.Controls["play"];
            Game g = (Game)b.Tag;
            bool absent = FindPlayer(g)==null;
            need |= absent;
            b.Text = Missing(g)!=null ? "查看缺项" : absent ? "选择播放器" : "开始游戏";
        }
        hint.Text = need ? "请选独立播放器，或把 FlashPlayer34_SA.exe 放在大厅旁。详见「先读我.txt」。" :
            "存档保存在本机。更换目录前请先备份。";
    }
    void Launch(Game g) {
        try {
            string missing = Missing(g);
            if (missing!=null) throw new FileNotFoundException("请完整解压游戏包。缺少以下文件或目录\n" + missing);
            string player = FindPlayer(g);
            if (player==null) {
                using (var dialog = new OpenFileDialog()) {
                    dialog.Title = "请选择可信的 Flash 独立播放器（非安装程序）";
                    dialog.Filter = "独立播放器 (*.exe)|*.exe";
                    dialog.InitialDirectory = Root;
                    if (dialog.ShowDialog(this)!=DialogResult.OK) return;
                    if (String.Equals(dialog.FileName,Application.ExecutablePath,StringComparison.OrdinalIgnoreCase))
                        throw new InvalidOperationException("请选择 Flash 播放器，不能选择游戏大厅。");
                    player = dialog.FileName;
                }
            }
            var start = new ProcessStartInfo(player, "\"" + Local(Folder(g),g.entry) + "\"");
            start.WorkingDirectory = Work(g);
            start.UseShellExecute = false;
            using (Process p = Process.Start(start)) {}
            if (FindPlayer(g)==null) chosen = player;
        } catch (Exception ex) { MessageBox.Show(this,ex.Message,g.name); }
        RefreshGames();
    }
    static Label Line(Control parent,string text,int x,int y,int w,int h,int size,string color,bool bold=false) {
        Label label = new Label();
        label.SetBounds(x,y,w,h);
        label.Text = text;
        label.UseMnemonic = false;
        label.TextAlign = ContentAlignment.MiddleLeft;
        label.Font = new Font("Microsoft YaHei UI",size,bold ? FontStyle.Bold : FontStyle.Regular,GraphicsUnit.Pixel);
        label.ForeColor = ColorTranslator.FromHtml(color);
        parent.Controls.Add(label);
        return label;
    }
    Lobby() {
        games = new JavaScriptSerializer().Deserialize<Game[]>(File.ReadAllText(Path.Combine(Root,"games.json")));
        Text = "经典 Flash 游戏厅";
        BackColor = ColorTranslator.FromHtml("#101421");
        StartPosition = FormStartPosition.CenterScreen;
        FormBorderStyle = FormBorderStyle.FixedSingle;
        MaximizeBox = false;
        AutoScroll = true;
        int height = 166 + 148 * games.Length;
        ClientSize = new Size(786,Math.Min(height,Screen.PrimaryScreen.WorkingArea.Height - 56));
        Line(this,"FLASH   /   本地合集",32,16,400,24,14,"#7DE3CC",true);
        Line(this,"经典游戏厅",30,42,420,48,32,"#F6F7FF",true);
        Line(this,String.Format("共 {0:D2} 款    ·    修复与增强版",games.Length),485,51,257,32,15,"#B4BBD2").TextAlign=ContentAlignment.MiddleRight;
        int i=0;
        foreach (Game g in games) {
            Panel card = new Panel();
            card.SetBounds(32,106+148*i,710,132);
            card.BackColor = ColorTranslator.FromHtml("#1E2539");
            Controls.Add(card);
            Line(card,(++i).ToString("D2"),20,16,68,52,34,g.color,true);
            Line(card,g.tag,18,72,82,26,14,g.color);
            Line(card,g.name,106,14,445,36,22,"#FFFFFF",true);
            Line(card,g.desc,106,49,450,37,14,"#CDD4E9");
            Line(card,g.tip,106,88,455,26,14,g.color);
            Button b = new Button();
            b.Name = "play";
            b.SetBounds(568,43,120,46);
            b.FlatStyle = FlatStyle.Flat;
            b.FlatAppearance.BorderSize = 0;
            b.BackColor = ColorTranslator.FromHtml(g.color);
            b.ForeColor = BackColor;
            b.Font = new Font("Microsoft YaHei UI",11,FontStyle.Bold);
            b.Cursor = Cursors.Hand;
            b.Tag = g;
            b.Click += (sender,e) => Launch((Game)((Button)sender).Tag);
            card.Controls.Add(b);
        }
        hint = Line(this,"",32,height-52,710,40,14,"#B4BBD2");
        Activated += (sender,e) => RefreshGames();
        RefreshGames();
    }
    [STAThread]
    static void Main() {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        try { Application.Run(new Lobby()); }
        catch (Exception ex) { MessageBox.Show("请完整解压，并检查 games.json。\n"+ex.Message,"游戏大厅"); }
    }
}
