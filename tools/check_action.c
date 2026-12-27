#include "../reference/choose_action.c"
#include <assert.h>
int main(void){
 assert(choose_action(false,false,NAN)==HOLD);
 assert(choose_action(true,true,NAN)==USE_RULE);
 assert(choose_action(true,false,1)==USE_RULE);
 assert(choose_action(true,true,0.89f)==HOLD);
 assert(choose_action(true,true,0.90f)==CHECK_LOCALLY);
}
