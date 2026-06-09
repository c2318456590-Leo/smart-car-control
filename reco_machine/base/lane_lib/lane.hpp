#include <iostream>
#define LINE_MAX 20
#define CROSS_MAX 20
using namespace std;

class Line
{
public:
    int counter = 0;
    short data[60] = { 0 };
    short fill_data[60];
    int start_row = 0;
    float grad_near = 0;
    int fill_length = 0;
	int line_length = 60;
    Line();
    Line(unsigned char dot, int row_num);
    ~Line();
    bool append(unsigned char* row, int &num);
    float get_grad_near();
    float get_grad_all();
    void fill_up();
    void clear();
    void print();
    void print_fill();

    bool get_state()
    {
        return state;
    }
    bool get_flag(){
        return flag_append; 
    }
    void set_flag(bool val) {
        flag_append = val;
    }
    /*重载 '<' */
    bool operator > (Line b) {
        if (this->start_row > b.start_row) {
            return true;
        }
        
        // else if (abs(this->start_row - b.start_row) < 4) {
        //     if (this->data[0] > b.data[0])
        //     {
        //         return true;
        //     }
        //     else {
        //         return false;
        //     }
        // }
        // else if (this->start_row - b.start_row > 4) {
        //     return true;
        // }
        
        else
        {
            return false;
        }

    }
    /*重载 '>'*/
    bool operator < (Line b) {
        if (this->start_row < b.start_row) {
            return true;
        }
        // else if (abs(this->start_row - b.start_row) < 4) {
        //     if (this->data[0] < b.data[0])
        //     {
        //         return true;
        //     }
        //     else {
        //         return false;
        //     }
        // }
        // else if (this->start_row - b.start_row < -4) {
        //     return true;
        // }
        else
        {
            return false;
        }
    }

private:
    bool flag_append = false;
    bool state = true;
    int none_counter = 0;
    
    unsigned char line_offset = 3;
};

class LineArrBase
{
public:
    list<Line> line_arr;
    void print();
    void add_line(Line line_t);
private:
    
};


class LaneLineArr:public LineArrBase
{
public:
    Line line_left = Line();
    Line line_right = Line();
    Line line_center = Line();
    LaneLineArr();
    ~LaneLineArr();
    void init(int lane_width);
    void find_lane();
    void get_side_line(int side);
    void get_center();
    void two_line_forecast();
    void filter();
    void clear();
    void lane_print();
private:
    int IMAGE_WIDTH = 80;
    int LANE_WIDTH = 48;
    float LANE_OFFSET_MINUS = 0.2;
    float LANE_OFFSET_PLUS = 0.4;
};

class Cross:public LineArrBase
{
public:
    int line_num = 0;
    Line center_line;
    Cross(Line line_t);
    ~Cross();
    bool append(Line cross_line);
    void get_center();
    void cross_print();
	int min_start_row();
	int	ave_start_row();
private:
    int OFFSET = 6;

};



class CrossLineArr :public LineArrBase
{
public:
    list <Cross> cross_arr;
    list <Cross> cross_arr_rec;
    CrossLineArr();
    ~CrossLineArr();
    void get_cross();
    void rec_cross();
    void get_center();
    void clear();
    void cross_arr_print();

private:

};

class LineArr
{
public:
    LineArr();
    ~LineArr();
    void init(int line_length_t);
    bool manage(unsigned char *row_lines_t, int length,int row);
    void filter_length(LineArrBase &lane_arr_t, int length_min, int length_max);
    void sort();
    void print();
    void update();
    void clear();
private:
    list<Line> line_now;
    list<Line> line_rec;
    int line_length = 4;
};
struct LineData
{   
    int num = 0;
    int start_row = 0;
    unsigned char point[60] = {0};
};

//创建一个LineArg结构体 
struct LinesData
{
    int line_num = 0;
    LineData lines[LINE_MAX];
};

struct CrossArgData
{
    int cross_num = 0;
    LinesData lines[CROSS_MAX];
};


struct LaneArg
{
    int num = 0;
    unsigned char point[60] = {0};
    float gradient = 0;
};

struct CrossArg
{
    int cross_num = 0;
    int cross_line[5] = { 0 };
    unsigned char point[5] = { 0 };
    unsigned char dis[5] = { 0 };
    float gradient[5] = {0};

};

extern "C" {

    void lane_init(int line_width_min,int line_width_max, int line_lenght_t, int lane_width, int cross_line_width);
    void lane_wrap(unsigned char* mask_data, LaneArg *lane_arg, CrossArg *cross_arg);
    void line_wrap(unsigned char* mask_data,LinesData* line_arg, CrossArgData *cross_arg);
}

