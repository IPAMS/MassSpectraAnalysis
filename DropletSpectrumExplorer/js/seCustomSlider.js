/******************************************************************************************************/
/** seCustomSlider: 
 *  A slightly enhanced Jquery Mobile slider: 
 */

/**
 * COnstructor: Creates a new parameter slider, comprising of an parameter slider and 
 * a range slider for parameter filtering, and connects it: 
 *  - creates two range form elements
 *  - creates a jquerytools slider and a rangeslider for the two range form elements
 *  - connects the update function to the slider 
 * 
 * @param {DataModel}: data a DataModel with the measurement data in it 
 * @param {ParameterSpacePoint}: actualPoint the parameter space point with contains the actual positions of the sliders
 * @param {Integer}: apIndex the index of the active parameter which is controlled by the created slider
 * @param {String}: apName the name of the active parameter which is controlled by the created slider
 * @param {Number}: stepIncrement the increment step of the created slider
 * @param {Function}:paramUpdateFunction a function which is executed when the parameter point part of the slider slider is dragged
 * @param {Function}:rangeUpdateFunction a function which is executed when the parameter range (filter) part of the slider slider is dragged
 */
var seCustomSlider =function(data,actualPoint,apIndex,apName,stepIncrement,paramUpdateFunction,rangeUpdateFunction){
    
    //add a slider row for every second slider 
    if (apIndex  % 2 == 0){
        $('#sliders').append(
            $('<div>',
                {'class':  'slider-row'})
        );
    }
    
    this.paramSlider = $('<input>',{
                  type:"range",
                  id:"slider-"+apName,
                  name:data.getActiveParameterNames()[apIndex],
                  min:data.getActiveMinimum(apIndex),
                  max:data.getActiveMaximum(apIndex),
                  step: stepIncrement,
                  value:0 });
              
    this.rangeSlider = 
            $('<div>',{"data-role":"rangeslider"}).append(
                $('<input>',{
                  type:"range",
                  id:"filterSlider_lower-"+apName,
                  name:"filter_lower_"+data.getActiveParameterNames()[apIndex],
                  min:data.getActiveMinimum(apIndex),
                  max:data.getActiveMaximum(apIndex),
                  step: stepIncrement,
                  value:data.getActiveMinimum(apIndex) }).after(
                    $('<input>',{
                        type:"range",
                        id:"filterSlider_upper-"+apName,
                        name:"filter_upper_"+data.getActiveParameterNames()[apIndex],
                        min:data.getActiveMinimum(apIndex),
                        max:data.getActiveMaximum(apIndex),
                        step: stepIncrement,
                        value:data.getActiveMaximum(apIndex) })
                   )                      
            );            
              
    this.paramChangeListener= function(event) {
        //console.log(event.originalEvent);
        var value = $("#slider-"+apName).attr('value');
        actualPoint.values[apIndex]= value;
        paramUpdateFunction(value);
    };
    
    this.rangeChangeListener= function(event){
        var lowerValue = $("#filterSlider_lower-"+apName).attr('value');
        var upperValue = $("#filterSlider_upper-"+apName).attr('value');
        console.log("lower "+lowerValue+ " upper "+upperValue);
        rangeUpdateFunction(lowerValue,upperValue,apIndex);
    }
                  
    //add the slider container and the slider to the slider row
    var row = $(".slider-row").last().append(
        $("<div>",{"class":  "slider-container"}).append(                
                this.paramSlider,
                this.rangeSlider,
                $("<div>",{"class": "slider-label",text: apName })
        )
    );
    
    //create a jquerytools slider for the previously generated range form element:   
    this.paramSlider.slider();
    this.paramSlider.bind( "change", this.paramChangeListener);
    this.paramSlider.hide();
    this.rangeSlider.rangeslider();
    this.rangeSlider.bind( "change", this.rangeChangeListener);
    $("input").hide();

};

seCustomSlider.prototype= {
    paramSlider:null,
    rangeSlider:null,
    paramChangeListener:null,
    rangeChangeListener:null,
    setValueWithoutEvent: function(newValue){
        this.paramSlider.unbind();
        this.paramSlider.val(newValue).slider("refresh");
        this.paramSlider.bind("change",this.paramChangeListener);
    }
};
/******************************************************************************************************/
