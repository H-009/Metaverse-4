class Theme(object):
    @staticmethod
    def theme(color="30,200,150",background="21,21,21",background2="19,19,19",background3="38,38,38"):
        theme = f'''
                                /* 全局样式 */
                                * {{
                                outline: none; /* 去除焦点虚线 */
                                }}
                                

                                /* 子界面 背景界面*/
                                #Center_set_Widget,
                                #scrollAreaWidgetContents,
                                #Center_Homepage_Page_Widget,
                                #Center_Details_Page_Widget
                                {{
                                    background-color:rgb({background})
                                }}
                                
                                #MusicPlayer_Bottom_Widget
                                {{
                                    background-color:rgb({background});
                                    border-radius: 5px;
                                }}
                                
                                /* 播放栏 */
                                #Play_Main_Widget
                                {{
                                    background-color:rgb({background2});
                                }}
                                
                                /* 菜单栏 背景界面*/
                                #Song_Menu_Widget
                                {{
                                    background-color:rgb({background3});
                                    border-radius: 5px 0px 0px 5px;
                                    
                                }}
                                
                                /* 标题栏 */
                                #Windows_Widget{{
                                    background-color:rgba(0,0,0,0);
                                }}


                                QListWidget {{
                                    background-color: rgba({background}); /* 设置QListWidget的背景色 */
                                    border: none;;
                                    border-radius: 0px;
                                }}

                                QListWidget::item {{
                                    background-color: rgba({background},0); /* 设置QListWidgetItem的背景色 */
                                    color:rgb({color}); /* 设置文字颜色 */
                                    padding: 5px; /* 设置每个项的内边距 */
                                }}

                                QListWidget::item:selected {{
                                    background-color: rgba({color},0.2); /* 设置选中项的背景色 */
                                    color:rgb({color}); /* 设置选中项的文字颜色 */
                                }}

                                QListWidget::item:hover {{
                                    background-color: rgba({color},0.1); /* 设置鼠标悬停时项的背景色 */
                                    color:rgb({color}); /* 设置选中项的文字颜色 */
                                }}





                                QScrollBar:vertical {{
                                    border: none; /*无边框*/
                                    background:rgb(0, 0, 0,0); /*透明背景*/
                                    width:5px; /*宽度*/
                                }}

                                QScrollBar::handle:vertical {{
                                    background: rgba({color},0.5); /*滑块颜色*/
                                    min-height: 20px; /*手柄最小高度*/
                                    max-height: 20px; /*手柄最大高度*/
                                    margin: 0 0px 0 0px; /*无外边框*/
                                    border-radius: 2px; /*圆角*/
                                }}
                                QScrollBar::add-line:vertical {{
                                    height: 0px; /*隐藏增加行*/
                                }}

                                QScrollBar::sub-line:vertical {{
                                    height: 0 px; /*隐藏滚动条轨道*/
                                }}

                                QScrollBar::sub-page:vertical {{
                                    background: rgba(0, 0, 0, 0); /*透明滚动条轨道*/
                                }}

                                QScrollBar::add-page:vertical {{
                                    background: rgba(0, 0, 0, 0); /*透明增加行*/
                                }}

                                
                                
                                
                                QSlider {{
                                    background-color: transparent;
                                }}
                                
                                /* 滑槽样式 - 细线设计 */
                                QSlider::groove:horizontal {{
                                    height: 4px;
                                    background: rgba({color}, 0.2);
                                    border-radius: 2px;
                                }}
                                /* 加粗的圆形滑块手柄 */
                                QSlider::handle:horizontal {{
                                    background: rgb(0,0,0,0);
                                    width: 20px;                  /* 加宽手柄 */
                                    border-radius: 2px;          /* 完全圆形 */
                                }}
                                
                                /* 滑动区域 */
                                QSlider::sub-page:horizontal {{
                                    background: rgba({color}, 0.5);
                                    height: 4px;
                                    border-radius: 2px;
                                }}
                                
                                QSlider::add-page:horizontal {{
                                    background: rgba({color}, 0.1);
                                    height: 4px;
                                    border-radius: 2px;
                                }}
                                
                                
                                QMenu {{
                                    background-color: rgba({background});
                                    border-radius: 3px;       /* 控制菜单整体圆角弧度 */
                                    font-weight: bold;
                                }}
                                QMenu::item {{
                                    padding: 5px 15px;
                                    color: rgb({color});
                                }}
                                QMenu::item:selected {{
                                    background-color: rgba({color},0.2);
                                    color:rgb({color});
                                }}
                                QMenu::separator {{
                                    background: rgb({color},0.2);
                                }}
                                                              
                                
                                
                                QComboBox {{
                                    border: 1px solid transparent;
                                    background-color: rgba({background},0.3);
                                    color: rgba({color});
                                    border-radius: 5px;
                                    padding: 5px;
                                    border: none;
                                }}
                                
                                QComboBox:hover {{
                                    background-color: rgba({color},0.3);
                                }}
                                                       
                                QComboBox:disabled {{
                                    background-color: rgba({color},0.1);
                                    color: rgba({color},0.5);
                                }}
                                
                                QComboBox::drop-down {{
                                    width: 20px;
                                    border-left: none;
                                    image: url(:/ico/MusicIco/down.png);
                                }}
                                
                                QComboBox QAbstractItemView {{
                                    background: rgba({background});
                                    color: rgba({color});
                                    outline: none;
                                    border: none;
                                }}
                                
                                QComboBox QAbstractItemView::item {{
                                    height: 20px;      /* 固定高度 */
                                    background-color: rgba({background},0.3);
                                    color: rgba({color});
                                    border-radius: 5px;
                                    padding: 5px;
                                    border: none;
                                }}
                                
                                QComboBox QAbstractItemView::item:hover {{ 
                                    background: rgba({color},0.3);
                                    color: rgba({color});
                                    
                                QComboBox::pressed{{
                                    background-color: rgba({color},0.3);
                                    color: rgb({background});
                                }}
                        
                                
                                }}

                                
                                '''

        return theme
