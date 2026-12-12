import math  # type: ignore  # noqa: F401
from time import time  # type: ignore  # noqa: F401
from typing import Optional
import random
from bridge import const
from bridge.auxiliary import aux, fld, rbt  # type: ignore  # noqa: F401
from bridge.const import State as GameStates
from bridge.router.actions import (# type: ignore  # noqa: F401
    Action,
    Actions,
    KickActions,
    StrategyActions
)



def clean_goal(field: fld.Field,gk,point):
    v11 = field.enemies[gk].get_pos() - point
    v12 = aux.rotate(v11, math.pi / 2).unity()*100+field.enemies[gk].get_pos()
    v13 = aux.rotate(v11, math.pi / 2 * 3).unity()*100+field.enemies[gk].get_pos()
    #field.strategy_image.draw_line(field.enemies[gk].get_pos(),v12,(0,0,0))
    #field.strategy_image.draw_line(field.enemies[gk].get_pos(),v13,(255,0,0))
    v14 = aux.get_line_intersection(field.enemy_goal.up,field.enemy_goal.down,point,v12,'SR' )
    v15 = aux.get_line_intersection(field.enemy_goal.up,field.enemy_goal.down,point,v13,'SR' )
    #if v14 != None:
        #field.strategy_image.draw_circle(v14,(255,0,0),10)
    #if v15 != None:
        #   field.strategy_image.draw_circle(v15,(0,0,255),10)

    if v15 == None and v14 != None:  #Just red dot
        v16 = (v14 + field.enemy_goal.up) / 2
        #field.strategy_image.draw_line(field.enemy_goal.up,v14)
        return True 
    elif v15 != None and v14 == None: #Just blue dot
        v16 = (v15 + field.enemy_goal.down) / 2
        #field.strategy_image.draw_line(field.enemy_goal.down,v15)
        return True
    elif v15 != None and v14 != None:
        v16 = (v14 + field.enemy_goal.up) /2
        v17 = (v15 + field.enemy_goal.down) /2
        if (v16-field.enemy_goal.up).mag() > (v17-field.enemy_goal.down).mag():
            return True
        else:   
            return True
    else:
        v14 = aux.get_line_intersection(field.enemy_goal.up,field.enemy_goal.down,point,v12,'LR' )
        v15 = aux.get_line_intersection(field.enemy_goal.up,field.enemy_goal.down,point,v13,'LR' )
        if v14 == None or v15 == None or (v14.y <= -400 and v15.y <= -400) or (v14.y >= 400 and v15.y >= 400):
            return True
        else:
            return False

        
def closest_point(field: fld.Field,at,enemy,point):
    b = 0
    for i in range(0,len(field.active_enemies(True))):
        if aux.dist(field.allies[at].get_pos(),point) < 1200 and aux.dist(field.active_enemies(True)[i].get_pos(),point) > 400 and aux.dist(field.allies[at].get_pos(),point) > 200 :
            b = b
        else:
            b+=1
    if b >=1 :
        return False
    else:
        return True
def clean_point(field: fld.Field,at,point):
    gdp = 0
    for gk in field.active_enemies(True):
        v111 = field.enemies[gk.r_id].get_pos() - field.allies[at].get_pos()
        v121 = aux.rotate(v111, math.pi / 2).unity()*100+field.enemies[gk.r_id].get_pos()  
        v131 = aux.rotate(v111, math.pi / 2 * 3).unity()*100+field.enemies[gk.r_id].get_pos()
        v1211 = v121 + (v121-field.allies[at].get_pos()).unity() * 10000
        v1311 = v131 + (v131-field.allies[at].get_pos()).unity() * 10000
        v12  = v1211 - v121
        v13  = v1311 - v131
        field.strategy_image.draw_line(field.enemies[gk.r_id].get_pos(),v121,(0,255,0))
        field.strategy_image.draw_line(field.enemies[gk.r_id].get_pos(),v131,(0,0,255))

        p1 = aux.closest_point_on_line(v121,v12,point)
        p2 = aux.closest_point_on_line(v131,v13,point)
        v22 = field.enemies[gk.r_id].get_pos() - (field.enemies[gk.r_id].get_pos()-point).unity() * 1
        #field.strategy_image.draw_line(point,v22,(255,0,255))
        #field.strategy_image.draw_line(p1,p2,(255,0,255))
        
        v14 = aux.get_line_intersection(point,v22,p1,p2,'SS' )
        if v14 == None:
            gdp += 1
        else:
            field.strategy_image.draw_circle(point,(0,0,255),10)
            
            
    if gdp > 2:
        field.strategy_image.draw_circle(point,(0,255,0),10)
        print("I am working!")
        return True
    else:
        return  False

    
def heatmap(field: fld.Field,at,enemy_df,enemy_gk):
    flg_b = False
    m_p = None
    m = 750
    m_p2 = None
    m2 = 750
    for x in range(-const.FIELD_DX*field.polarity,const.FIELD_DX*field.polarity,100*field.polarity):
        for y in range(-const.FIELD_DY*field.polarity,const.FIELD_DY*field.polarity,100*field.polarity):
            if aux.is_point_inside_circle(aux.Point(x,y),field.allies[at].get_pos(),1200):      
                if clean_goal(field,enemy_gk,aux.Point(x,y)) and closest_point(field,at,enemy_df,aux.Point(x,y)) and clean_point(field,at,aux.Point(x,y)):
                    field.strategy_image.draw_circle(aux.Point(x,y),(0,255,0),10)
                    if aux.dist(aux.Point(x,y),field.allies[at].get_pos()) < m and aux.dist(aux.Point(x,y),field.enemies[enemy_gk].get_pos()) > 300:
                        m_p = aux.Point(x,y)
                        m = aux.dist(aux.Point(x,y),field.allies[at].get_pos())
                        flg_b = True
                elif closest_point(field,at,enemy_df,aux.Point(x,y)) :
                    field.strategy_image.draw_circle(aux.Point(x,y),(200,55,0),10)
                    if aux.dist(aux.Point(x,y),field.allies[at].get_pos()) < m2:
                        m_p2 = aux.Point(x,y)
                        m2 = aux.dist(aux.Point(x,y),field.allies[at].get_pos())
                else:
                
                    field.strategy_image.draw_circle(aux.Point(x,y),(255,0,0),10)
                if flg_b:
                    break
            else:
                continue
        if flg_b:
            break

       
    if m_p != None:
        field.strategy_image.draw_circle(m_p,(0,0,255),20)
        return m_p
        
    else:
        return m_p2


