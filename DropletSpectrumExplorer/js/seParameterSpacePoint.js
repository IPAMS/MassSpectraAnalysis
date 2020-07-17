/*******************************************************************************************************/
/** ParameterSpacePoint: 
 *  This class defines a point in the parameter space which has an arbitrary number of (numeric) parameter dimensions
 */

/**
 * Class constructor
 *  
 * @param {Array(String)}: parameters: Array of strings with the names of the parameter dimensions of the space in which this point is defined 
 */ 
function seParameterSpacePoint(parameters){
	this.params = parameters; // the names of parameter dimensions of the parameter space 
	this.values = new Array(parameters.length); // the actual values of the parameters (the actual coordinate of the point in the individual space dimensions) 
	for (var i =0; i<this.values.length; i++){
	    this.values[i] = 0; 
	}
}

seParameterSpacePoint.prototype= {
	numParams: null, // the array of numeric parameter names
	values: null,    // the array of numeric values of the numeric parameters
	
	/**
	 * Prints the content of this parameterSpacePoint for diagnostic purposes 
	 * 
	 * @return {String}: a diagnose string, which contains the values of the individual dimensions
	 */
	diagnosePrint: function(){
		var result = "Diagnose Print: <br>"
		for (var i=0; i<this.values.length; i++){
			result = result+ this.params[i]+"  -->["+ this.values[i]+"] ";
		}
		return result; 
	}	
}
/******************************************************************************************************/
