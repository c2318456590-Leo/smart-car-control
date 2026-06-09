#include <iostream>
#include <list>
#include "lane.hpp"
#include <iomanip>
#include <math.h>

using namespace std;
// #define DEBUG

int LINE_WIDTH_MIN = 3;
int LINE_WIDTH_MAX = 5;


int find_line(unsigned char * line_row, int offset, unsigned char *point_line )
{

    int line_width_min,line_width_max;
    unsigned short int black_dot_counter, white_dot_counter;
    int line_counter = 0;

    line_width_min = LINE_WIDTH_MIN;
    line_width_max = LINE_WIDTH_MAX + offset;
    #ifdef DEBUG
        for (int i = 0; i < 80; i++) {
            if (line_row[i] != 0) {
                cout << "1";
            }
            else {
                cout << "0";
            }
        }
        cout<<endl;
    #endif

    if(line_row[0] != 0)
    {
        white_dot_counter = 1;
        black_dot_counter = 0;
    }
    else
    {
        white_dot_counter = 0;
        black_dot_counter = 1;
    }

        
    for (int point = 1; point < 80; point++) {
        // print(point)
        // 白色到黑色
        if(line_row[point] == 0 && line_row[point - 1] != 0){
            
            if(white_dot_counter <= line_width_max && (white_dot_counter >= line_width_min) && black_dot_counter >= line_width_min)
            {    
				point_line[line_counter++] = (point - (white_dot_counter / 2));
			}
			black_dot_counter = 0;
            //else if(point == white_dot_counter){
                //white_line[++white_line_counter] = (point - (line_width_min / 2));
            //}      
        }
            
        // 黑色到白色
        else if(line_row[point] != 0 && line_row[point - 1] == 0){
            white_dot_counter = 0;
            //else if (point == black_dot_counter){
                //black_line[++black_line_counter] = (point - (line_width_min / 2));
            //}
                
        }
            
        if(line_row[point] != 0)
            white_dot_counter += 1;
        else
            black_dot_counter += 1;
    }
        

    //// 最后为白色
    //if(line[WIDTH - 1] != 0 && (white_dot_counter > line_width_min / 2))
    //     white_line[++white_line_counter] =(WIDTH - 1 - white_dot_counter + (line_width_min / 2));
    //// 最后一个为黑色
    //else if(line[WIDTH - 1] == 0 and (black_dot_counter > line_width_min / 2))
    //    black_line[++black_line_counter] = (WIDTH - 1 - black_dot_counter + (line_width_min / 2));
    #ifdef DEBUG
    cout<<"line is:"<<line_counter<<"  line index:";
	// cout<<"white:";
    for(int i=0;i<line_counter;i++){
	    cout<<int(point_line[i])<<" ";
    }
    cout<<endl;
    #endif
    // print("black dot is:", black_line_counter)
    // print("white line is:", white_line)
    // print("black line is:", black_line)

    return line_counter;
}

Line::Line()
{

    counter = 0;
    start_row = 0;
}

Line::Line(unsigned char dot, int row_num)
{
    data[0] = dot;
    counter = 1;
    start_row = row_num;
}

Line::~Line()
{
}

bool Line::append(unsigned char* row, int &num) {
    int error_t = 0;
    #ifdef DEBUG
        cout << "append: ";
        this->print();
    #endif // DEBUG
    if (num == 0) {
        state = false;
        //cout << "false" << endl;
        return false;
    }
    else
    {
        for(int i=0;i<num;i++)
        {
            error_t = abs((int)row[i] - (int)data[counter-1]);
            //cout << "order" << i << ":" << (int)error_t <<" row:" <<(int)row[i] << " ";
            if (error_t < line_offset)
            {   
                data[counter] = row[i];
                counter++;
                int i_t = i;
                while (i_t < num - 1) {
                    row[i_t] = row[i_t + 1];
                    i_t++;
                }
                num = num - 1;
                //cout << "true" << endl;
                this->set_flag(true);
                return true;
            }
        }

        state = false;
        //cout << "false" << endl;
        return false;
    }
}

float Line::get_grad_near()
{   
    int trend = 0;
    int start_index, end_index;
    int data_tmp = data[1];
    int counter_change = 0;
    int counter_tmp = 0;
    float grad = 0;
    if(counter > 5){
        trend = 0;
        int i = 2;
        //cout << "data:";
        for (; i < counter; i++) {
            // 趋势检测
            //cout << i <<":" << (int)data[i] << " ";
            if ((int)data[i] - (int)data[i - 1] > 0) {
                if (trend < 0) {
                    end_index = i - 1;
                    break;
                }
                else if (trend == 0) {
                    trend = 1;
                }
                counter_change++;
                if (counter_change >= 2 && i > 5) {
                    break;
                }
                counter_tmp = 1;
            }
            else if (data[i] - data[i - 1] < 0) {
                if (trend > 0) {
                    end_index = i - 1;
                    break;
                }
                else if (trend == 0) {
                    trend = -1;
                }
                counter_change++;
                if (counter_change >= 2 && i > 5) {
                    break;
                }
                counter_tmp = 1;
            }
            else {
                counter_tmp++;
            }
        }
        //cout << "counter_tmp:" << counter_tmp << " counter_change:" << counter_change <<endl;
        if (counter_change <= 2 && counter_tmp >= 4 && trend !=0) {
            grad = (float)1 / (counter_tmp) * trend;
        }
        else {
            grad = (float)(data[5] - data[1]) / 4;
        }
        return grad;
    }
    else{
        grad = (float)(data[4] - data[0]) / 4;
        return grad;
    }
        return 0.0f;

}

float Line::get_grad_all()
{

    return (float)(this->data[counter - 1] - this->data[0]) / (float)(counter - 1);
}

void Line::fill_up()
{
    char s = ' ';
    grad_near = this->get_grad_near();
    for (int i = 0; i <= start_row; i++) {
        fill_data[i] = this->data[1] - (unsigned char)(grad_near * (this->start_row + 1 - i));
    }

    for (int i = 1; i < this->counter; i++) {
        fill_data[start_row+i] = this->data[i];
    }
    this->fill_length = this->start_row + this->counter;
}

void Line::clear()
{
    for (int i = 0; i < counter; i++) {
        data[i] = 0;
    }
    for (int i = 0; i < fill_length; i++) {
        fill_data[i] = 0;
    }
    start_row = 0;
    counter = 0;
    fill_length = 0;
}

void Line::print()
{   
    cout << "line start:" << this->start_row << " len:" << counter << " grad:" << get_grad_near() << " point:";
    for (int i = 0; i < counter; i++) {
        cout << (int)data[i] << " ";
    }
    cout << endl;
}
void Line::print_fill()
{
    cout << "line start:" << this->start_row << " len:" << counter << " grad:" << get_grad_near() << " fill point:";
    for (int i = 0; i < fill_length; i++) {
        cout << (int)fill_data[i] << " ";
    }
    cout << endl;
}


LineArr::LineArr()
{
    
}

LineArr::~LineArr()
{
}

void LineArr::init(int line_length_t)
{
    this->line_length = line_length_t;
}

bool LineArr::manage(unsigned char* row_lines_t, int length, int row) 
{
    bool flag_lines[10];
    
    
    if (line_now.size() == 0) {
        if (length == 0) {
            return true;
        }
        for (int i = 0; i < length; i++)
        {
            //cout << "append:" << (int)row_lines_t[i] << " " << endl;
            line_now.push_back(Line(row_lines_t[i], row));
        }
    }
    else
    {
        list<Line>::iterator it = line_now.begin();
        while (it != line_now.end()) {
            it->set_flag(false);
            it++;
        }
        for (int i = 0; i < length; i++) {
            flag_lines[i] = false;
        }
        // cout << "line now num:" << line_now.size() << endl;
        for(it = line_now.begin(); it != line_now.end();  )
        {
            //it->print();
            if (it->get_flag() == false) {
                if(it->append(row_lines_t, length) == false)
                {

                    if (it->counter >= this->line_length) {
                        line_rec.push_back(*it);
                    }
                    list<Line>::iterator it_tmp = it;
                    it++;
                    line_now.erase(it_tmp);
                    continue;
                }
            }
            it++;
            //cout << "line now num:" << line_now.size() << endl;
        }

        for (int i = 0; i < length; i++)
        {
            //cout << "append:" << (int)row_lines_t[i] << " " << endl;
            line_now.push_back(Line(row_lines_t[i], row));
        }
    }
    return true;
}

void LineArr::update() 
{
    list<Line>::iterator it = line_now.begin();
    while (it != line_now.end()) {
        list<Line>::iterator it_tmp = it;
        line_rec.push_back(*it);
        it++;
        line_now.erase(it_tmp);
    }
}

void LineArr::clear()
{
    this->line_now.clear();
    this->line_rec.clear();
}

void LineArr::filter_length(LineArrBase &lane_arr_t,int length_min, int length_max)
{
    list <Line>::iterator it = line_rec.begin();
    for(;it!=line_rec.end();it++)
    {
        if (it->counter >= length_min && it->counter < length_max) {
            //cout << "add" << endl;
            lane_arr_t.add_line(*it);
        }
    }
}

void LineArr::sort()
{
    this->line_rec.sort();
    this->line_now.sort();
}

void LineArr::print()
{
    cout << "before num:" << line_rec.size() << " list" << endl;
    list<Line>::iterator it = line_rec.begin();
    for (; it != line_rec.end(); it++)
    {
        it->print();
    }
    cout << endl;
    cout << "now num:" << line_now.size() << " list" << endl; 
    for (it = line_now.begin(); it != line_now.end(); it++)
    {
        it->print();
    }
    cout << endl;
}

void LineArrBase::add_line(Line line_t)
{
    this->line_arr.push_back(line_t);
}
void LineArrBase::print()
{
    cout << "line num:" << line_arr.size() << " list" << endl;
    list<Line>::iterator it = line_arr.begin();
    for (; it != line_arr.end(); it++)
    {
        it->print();
    }
    cout << endl;
}
int CROSS_LINE_DIS_MIN = 6;
int CROSS_LINE_DIS_MAX = 8;
Cross::Cross(Line line_t)
{
    this->add_line(line_t);
    this->line_num = 1;
}

Cross::~Cross()
{
}

bool Cross::append(Line cross_line)
{
    if (line_arr.size() == 0){
        
        this->add_line(cross_line);
        this->line_num += 1;
        return true;
    }
    
    else {
        list <Line>::iterator line_last = this->line_arr.end();
        line_last--;
        //line_last->print();
        //cross_line.print();
        float grad_t = abs(line_last->get_grad_all() - cross_line.get_grad_all());
        int line_dis_x = abs((int)line_last->data[0] - (int)cross_line.data[0]);
        int line_dis_y = abs((int)(line_last->start_row + (line_last->counter) / 2) -
            (int)(cross_line.start_row + (cross_line.counter) / 2));
        //cout << "grad:" << grad_t << "dis x:" << line_dis_x << "dis y:" << line_dis_y << endl;

        if (grad_t < 0.6 && CROSS_LINE_DIS_MIN <= line_dis_x <= CROSS_LINE_DIS_MAX && line_dis_y < OFFSET) {
            this->add_line(cross_line);
            line_num += 1;
            return true;
        }
    }
    return false;
}

void Cross::get_center()
{
    if(line_num > 1) {
        list <Line>::iterator it = this->line_arr.begin();
        for (int i = 0; i < (int)line_num / 2; i++) {
            it++;
        }
        center_line = *it;
    } 
    center_line.get_grad_all();
}
int Cross::ave_start_row()
{
	int min_start_row, max_start_row, sum_start_row;
	list <Line>::iterator it = this->line_arr.begin();
	min_start_row = it->start_row;
	max_start_row = min_start_row;
	sum_start_row = 0;
    for (; it!= this->line_arr.end();) {
        if(it->start_row < min_start_row){
			min_start_row = it->start_row;
		}
		if(it->start_row > max_start_row){
			max_start_row = it->start_row;
		}
		sum_start_row = sum_start_row + it->start_row;
		it++;
    }
	sum_start_row = (sum_start_row - min_start_row - max_start_row) / (this->line_num-2);
	// cout << "ave_start_row:" << sum_start_row << endl;
	return sum_start_row;
	
}

int Cross::min_start_row()
{
	int start_row = 0;
	list <Line>::iterator it = this->line_arr.begin();
	start_row = it->start_row;
    for (; it!= this->line_arr.end();) {
        if(it->start_row < start_row){
			start_row = it->start_row;
		}
		it++;
    }
	return start_row;
	
}
void Cross::cross_print()
{
    this->get_center();
    list <Line>::iterator it = this->line_arr.begin();
    for (; it!= this->line_arr.end();) {
        it->print();
        it++;
    }
    cout << "center line:";
    center_line.print();
}

CrossLineArr::CrossLineArr()
{
}

CrossLineArr::~CrossLineArr()
{
}

void CrossLineArr::get_cross()
{
    list <Line>::iterator it = line_arr.begin();
    bool flag = false;
    while(it != line_arr.end()) {
        if (line_arr.size() == 0) {
            cross_arr.push_back(Cross(*it));
        }
        else {
            flag = false;
            list <Cross>::iterator it_cross = cross_arr.begin();
            for (; it_cross != cross_arr.end(); it_cross++) {
                if (it_cross->append(*it)) {
                    flag = true;
                    break;
                }
            }
            if (flag == false) {
                this->cross_arr.push_back(Cross(*it));
            }

        }
        it++;
    }
    this->rec_cross();

}

void CrossLineArr::rec_cross()
{
    list <Cross>::iterator it_cross = cross_arr.begin();
    while(it_cross != cross_arr.end()) {
        if (it_cross->line_num >= 3) {
            it_cross->get_center();
            cross_arr_rec.push_back(*it_cross);
            
        }
        it_cross++;
    }
}

void CrossLineArr::get_center()
{
}

void CrossLineArr::clear()
{
    this->cross_arr.clear();
    this->cross_arr_rec.clear();
    this->line_arr.clear();

}

void CrossLineArr::cross_arr_print()
{
    list <Cross>::iterator it_cross = cross_arr_rec.begin();
    int i = 1;
    while(it_cross != cross_arr_rec.end()) {
        cout << "cross:" << i << "  ";
        i++;
        it_cross->cross_print();
        it_cross++;
    }

}


LaneLineArr::LaneLineArr()
{

}

LaneLineArr::~LaneLineArr()
{
    
}

void LaneLineArr::init(int lane_width)
{
    this->LANE_WIDTH = lane_width;
}

void LaneLineArr::find_lane()
{   
    //cout << line_arr.size() << endl;
    switch (line_arr.size())
    {
    case 0:
        //cout << 0 << endl;
        break;
    case 1: {
        //cout << 1 << endl;
        if ((int)line_arr.begin()->data[0] > this->IMAGE_WIDTH / 2 - 1)
        {
            line_right = *line_arr.begin();
        }
        else
        {
            line_left = *line_arr.begin();
        }
        break;
    }  
    default: {
        //cout << 2 << endl;
        if ((int)line_arr.begin()->data[0] > this->IMAGE_WIDTH / 2 - 1)
        {
            line_right = *line_arr.begin();
            line_arr.pop_front();
            get_side_line(0);
        }
        else
        {
            line_left = *(line_arr.begin());
            line_arr.pop_front();
            get_side_line(1);
        }
        break;
    }
    }
    return;

}

void LaneLineArr::get_side_line(int side)
{
    Line* first_line;
    if (side != 1) {
        first_line = &line_right;
    }
    else {
        first_line = &line_left;
    }
    list <Line>::iterator it = line_arr.begin();
    int lane_length_min = (1 - this->LANE_OFFSET_MINUS) * this->LANE_WIDTH;
    int lane_length_max = (1 + this->LANE_OFFSET_PLUS) * this->LANE_WIDTH;
    int error = 0;
    int index_start, index_end;
    bool flag = false;
	int compare_counter = 0;
    for (; it != line_arr.end(); it++) {
        index_start = max(it->start_row, first_line->start_row);
        index_end = min(it->start_row + it->counter, first_line->start_row + first_line->counter);
        flag = false;
        //it->print();
        //cout << "error:";
		compare_counter = 0;
        for (int i = index_start; i < index_end; i++) {
            error = abs((int)first_line->data[i - first_line->start_row] - (int)it->data[i - it->start_row]);
            //cout << error << " ";
            if (error > lane_length_min && error < lane_length_max) {
                flag = true;
				compare_counter++;
            }
            else {
                flag = false;
                break;
            }
			if(compare_counter > 10){
				break;
			}
        }
        //cout << endl;
        if (flag == true) {
            if (side == 0) {
                line_left = *it;
            }
            else {
                line_right = *it;
            }
            return;
        }

        
    }
}

void LaneLineArr::get_center()
{
    if (line_left.counter == 0){
        if (line_right.counter == 0) {
            return;
        }
        else {
            line_center.start_row = line_right.start_row;
            // line_center.counter = line_right.counter;
			line_center.counter = 0;
            //cout << "grad:" << abs(line_right.get_grad_near()) << " ";
            float angle_t = atan(abs(line_right.get_grad_near()));
            //cout << "anele:" << 180.0/3.14159265*angle_t << " ";
            int lane_div = (float)LANE_WIDTH / cos(angle_t) / 2;
            //cout << "div:" << lane_div << endl;
            //int lane_div = (int)this->LANE_WIDTH * (1+abs(line_right.get_grad_near()))/2;
            for (int i = 0; i < line_right.counter; i++) {
                line_center.data[i] = line_right.data[i] - lane_div;
            }
            
            //line_center.fill_up();
            for (int i = 0; i < line_right.fill_length; i++) {
                line_center.fill_data[i] = line_right.fill_data[i] - lane_div;
            }
            line_center.grad_near = line_right.grad_near;
            line_center.fill_length = line_right.fill_length;
			// line_center.counter = line_right.counter;
            return;
        }
    }
    else {
        if (line_right.counter == 0) {
            line_center.start_row = line_left.start_row;
            line_center.counter = 0;
			// line_center.counter = line_left.counter;
            // 这里不对，需要修改
            float angle_t = atan(abs(line_right.get_grad_near()));
            int lane_div = (float)LANE_WIDTH / cos(angle_t)/2;
            //int lane_div = (int)this->LANE_WIDTH * (1+abs(line_left.get_grad_near()))/2;
            for (int i = 0; i < line_left.counter; i++) {
                line_center.data[i] = line_left.data[i] + lane_div;
            }
            //line_left.fill_length
            for (int i = 0; i < line_left.fill_length; i++) {
                line_center.fill_data[i] = line_left.fill_data[i] + lane_div;
            }
            //line_center.fill_up();
            line_center.grad_near = line_left.grad_near;
            line_center.fill_length = line_left.fill_length;
			// line_center.counter = line_left.counter;
            return;
        }
        else {
            two_line_forecast();
            int end_index_l = line_left.start_row + line_left.counter;
            int end_index_r = line_right.start_row + line_right.counter;
            int end_index_c = min(end_index_l, end_index_r);
            line_center.grad_near = (line_left.get_grad_near()+ line_right.get_grad_near())/2;
            line_center.fill_length = end_index_c;
            for (int i = 0; i < end_index_c; i++) {
                line_center.fill_data[i] = (line_left.fill_data[i] + line_right.fill_data[i]) / 2;
            }
            line_center.fill_length = end_index_c;
			if(line_left.counter > line_right.counter){
				line_center.counter = line_right.counter;
			}
			else{
				line_center.counter = line_left.counter;
			}
			
            return;
        }
    }      
}

void LaneLineArr::two_line_forecast()
{
    bool left_near = true;
    int index_start = line_left.start_row;
    Line* near_line, *far_line;
    near_line = &line_right;
    far_line = &line_left;
    if (line_left.start_row < line_left.start_row) {
        left_near = false;
        index_start = line_right.start_row;
        near_line = &line_left;
        far_line = &line_right;
    }

    int forecast_lane_width = abs(near_line->fill_data[index_start] - far_line->fill_data[index_start]);
    if (forecast_lane_width > this->LANE_WIDTH * (1 + abs(near_line->get_grad_near())) || \
        forecast_lane_width < (1 - this->LANE_OFFSET_MINUS) * this->LANE_WIDTH) {
        far_line->grad_near = near_line->get_grad_near();
        for (int i = 0; i <= far_line->start_row; i++) {
            far_line->fill_data[i] = far_line->data[1] - far_line->grad_near * (far_line->start_row - i + 1);
        }
    }      
}
void LaneLineArr::filter() {
    this->find_lane();
    this->line_left.fill_up();
    this->line_right.fill_up();
    this->get_center();
    return;
}

void LaneLineArr::clear()
{
    this->line_arr.clear();
    this->line_left.clear();
    this->line_right.clear();
    this->line_center.clear();
}
    

void LaneLineArr::lane_print()
{
    cout << "left grad:" << setprecision(4) << line_left.grad_near << "lane:[";
    for (int i = 0; i < line_left.fill_length; i++) {
        cout << (int)line_left.fill_data[i] << " ";
    }
    cout << "]" << endl;
    cout << "right grad:" << setprecision(4) << line_right.grad_near << "lane:[";
    for (int i = 0; i < line_right.fill_length; i++) {
        cout << (int)line_right.fill_data[i] << " ";
    }
    cout << "]" << endl;
    cout << "center grad:" << setprecision(4) << line_center.grad_near <<"lane:[";
    for (int i = 0; i < line_center.fill_length; i++) {
        cout << (int)line_center.fill_data[i] << " ";
    }
    cout << "]" << endl;
}

LineArr line_arr;
LaneLineArr lane_arr;
CrossLineArr cross_arr;

void lane_init(int line_width_min, int line_width_max, int line_lenght_t,int lane_width,int cross_line_width) 
{
    LINE_WIDTH_MIN = line_width_min;
    LINE_WIDTH_MAX = line_width_max;
    line_arr.init(line_lenght_t);
    lane_arr.init(lane_width);
    CROSS_LINE_DIS_MIN = cross_line_width - 1;
    CROSS_LINE_DIS_MAX = cross_line_width + 1;
}
void line_wrap(unsigned char* mask_data,LinesData* line_arg, CrossArgData *cross_arg)
{
    line_arr.clear();
    lane_arr.clear();
    cross_arr.clear();

    unsigned char tmp[10];
    int length = 0;
    long start_row = 0;
    for (int i = 0; i < 60; i++) {
        #ifdef DEBUG
            cout << "row:" << i << endl;
        #endif
        start_row = 60 - i - 1;
        length = find_line(mask_data + start_row * 80, 2, tmp);
        line_arr.manage(tmp,length, i);
        //
    }
    line_arr.update();
    line_arr.sort();
    line_arr.filter_length(lane_arr, 15, 100);

    list <Line>::iterator it_line= lane_arr.line_arr.begin();
    line_arg->line_num = 0;
    while(it_line != lane_arr.line_arr.end()) {
        if(line_arg->line_num >= LINE_MAX){
            break;
        }
        line_arg->lines[line_arg->line_num].start_row  = it_line->start_row;
        line_arg->lines[line_arg->line_num].num = it_line->counter;
        for(int i = 0; i < it_line->counter; i++){
            line_arg->lines[line_arg->line_num].point[i] = it_line->data[i];
        }

        line_arg->line_num++;
        it_line++;
    }

    line_arr.filter_length(cross_arr, 5, 20);
    cross_arr.get_cross();
    // cross_arr.get_cross();
    // 迭代获取十字路口的数据
    int cross_num = 0;
    list <Cross>::iterator it_cross = cross_arr.cross_arr_rec.begin();

    while(it_cross !=  cross_arr.cross_arr_rec.end()) {

        int line_num = 0;
        it_line = it_cross->line_arr.begin();
        while(it_line != it_cross->line_arr.end()) {
            if(line_num >= LINE_MAX){
                break;
            }
            cross_arg->lines[cross_num].lines[line_num].start_row  = it_line->start_row;
            cross_arg->lines[cross_num].lines[line_num].num = it_line->counter;
            for(int i = 0; i < it_line->counter; i++){
                cross_arg->lines[cross_num].lines[line_num].point[i] = it_line->data[i];
            }
            // 线数加一, 迭代加1
            line_num++;
            it_line++;
        }
        // 获取线的数量
        cross_arg->lines[cross_num].line_num = line_num;
        // 十字路口数加一, 迭代加1
        cross_num++;
        it_cross++;
    }
    // 获取十字路口数量
    cross_arg->cross_num = cross_num;
    
    #ifdef DEBUG
        line_arr.print();
        lane_arr.lane_print();
        cross_arr.cross_arr_print();
        cross_arr.print();
    #endif // DEBUG
    
}

void lane_wrap(unsigned char* mask_data, LaneArg *lane_arg, CrossArg *cross_arg)
{   
    //cout << "rows:" << rect_width << endl;
    //cout << "height:" << rect_height << endl;
    line_arr.clear();
    lane_arr.clear();
    cross_arr.clear();
    unsigned char tmp[10];
    int length = 0;
    long start_row = 0;
    for (int i = 0; i < 60; i++) {
        #ifdef DEBUG
            cout << "row:" << i << endl;
        #endif
        start_row = 60 - i - 1;
        length = find_line(mask_data + start_row * 80, 2, tmp);
        line_arr.manage(tmp,length, i);
        //
    }
    //test.print();
    line_arr.update();
    line_arr.sort();
    
    line_arr.filter_length(lane_arr, 15, 100);
    
    lane_arr.filter();
    //lane_arr.print();
    //lane_arr.line_left.print();
    //lane_arr.lane_print();
    //lane_arr.line_left.print();
    //lane_arr.line_center.print_fill();
    if (lane_arr.line_center.fill_length == 0) {
        lane_arg->gradient = 0;
        //= lane_arr.line_center.fill_data[0];
		lane_arg->num = 0;
        lane_arg->point[0] = 40;

    }
    else {
        lane_arg->gradient = lane_arr.line_center.grad_near;
        lane_arg->num = lane_arr.line_center.counter;
        //= lane_arr.line_center.fill_data[0];
        for (int i = 0; i < lane_arr.line_center.fill_length; i++) {
            lane_arg->point[i] = lane_arr.line_center.fill_data[i];
        }
    }
    
    line_arr.filter_length(cross_arr, 4, 20);
    cross_arr.get_cross();
    cross_arg->cross_num = cross_arr.cross_arr_rec.size();
    
    
    if (cross_arg->cross_num == 0) {
        cross_arg->gradient[0] = 0;
        cross_arg->point[0] = 40;
        cross_arg->cross_line[0] = 0;
        cross_arg->dis[0] = 60;
    }
    else {
        int i_t = 0; 
        list <Cross>::iterator it = cross_arr.cross_arr_rec.begin();
        cross_arg->dis[0] = it->center_line.start_row;
        for (; it != cross_arr.cross_arr_rec.end(); it++) {
            cross_arg->gradient[i_t] = it->center_line.get_grad_near();
            cross_arg->point[i_t] = it->center_line.data[0];
            cross_arg->cross_line[i_t] = it->line_arr.size();
            cross_arg->dis[i_t] = it->ave_start_row();
            // it->center_line.print();
            i_t++;

        }
    }
    
#ifdef DEBUG
    line_arr.print();
    lane_arr.lane_print();
    cross_arr.print();
    cross_arr.cross_arr_print();

#endif // DEBUG


    //cross_arr.print();

}
